package httpapi_test

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/NAEOS-foundation/naeos-intelligence/internal/evidence"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/httpapi"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/classifier"
	intctx "github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/context"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/orchestrator"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/planner"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/model"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/postgres"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/ratelimit"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/runtime"
)

type e2eFakeVerifier struct {
	principal httpapi.Principal
	err       error
}

func (f e2eFakeVerifier) Verify(context.Context, string) (httpapi.Principal, error) {
	return f.principal, f.err
}

func e2ePostgresDSN(t *testing.T) string {
	t.Helper()
	if os.Getenv("NAEOS_POSTGRES_INTEGRATION") != "1" {
		t.Skip("set NAEOS_POSTGRES_INTEGRATION=1 to run PostgreSQL E2E test")
	}
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		t.Fatal("DATABASE_URL must be set for PostgreSQL E2E test")
	}
	return dsn
}

func e2ePostgresStore(t *testing.T, ctx context.Context) *postgres.Store {
	t.Helper()
	dsn := e2ePostgresDSN(t)
	if err := postgres.Up(ctx, migrationDSN(t), "../../migrations"); err != nil {
		t.Fatalf("apply migrations: %v", err)
	}
	pool, err := postgres.OpenPool(ctx, dsn)
	if err != nil {
		t.Fatalf("open pool: %v", err)
	}
	t.Cleanup(func() { pool.Close() })
	return postgres.New(pool)
}

func e2ePostgresHandler(t *testing.T, ctx context.Context) (http.Handler, *postgres.Store) {
	t.Helper()
	store := e2ePostgresStore(t, ctx)
	auth := httpapi.Authenticator{Verifier: e2eFakeVerifier{principal: httpapi.Principal{
		Issuer: "https://issuer.example/auth/v1",
		Subject: "e2e-user",
		ClientID: "e2e-client",
		Scopes:   map[string]bool{"intelligence:write": true, "intelligence:read": true},
	}}}
	return httpapi.NewHandler(store, auth, ratelimit.NewLimiter(100, 100), httpapi.MustTestValidator(), nil), store
}

func e2ePostgresHandlerWithOrchestrator(t *testing.T, ctx context.Context) (http.Handler, *postgres.Store) {
	t.Helper()
	store := e2ePostgresStore(t, ctx)
	auth := httpapi.Authenticator{Verifier: e2eFakeVerifier{principal: httpapi.Principal{
		Issuer: "https://issuer.example/auth/v1",
		Subject: "e2e-user",
		ClientID: "e2e-client",
		Scopes:   map[string]bool{"intelligence:write": true, "intelligence:read": true},
	}}}
	cl := classifier.NewRuleClassifier()
	cb := intctx.NewRuleBuilder()
	pl := planner.NewRulePlanner()
	reg := model.NewRegistry()
	_ = reg.Register(&mockProvider{id: "e2e-provider"})
	rp := runtime.NewProcessor(reg, nil)
	dsn := e2ePostgresDSN(t)
	pool, err := postgres.OpenPool(ctx, dsn)
	if err != nil {
		t.Fatalf("open evidence pool: %v", err)
	}
	t.Cleanup(func() { pool.Close() })
	orch := orchestrator.NewOrchestratorWithEvidence(cl, cb, pl, rp, evidence.New(pool), nil)
	return httpapi.NewHandler(store, auth, ratelimit.NewLimiter(100, 100), httpapi.MustTestValidator(), orch), store
}

func TestE2EPostgresSubmitGetCancel(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	h, store := e2ePostgresHandler(t, ctx)

	body := `{"purpose":"e2e submit get cancel","execution_mode":"analysis_only","desired_outputs":["trace"]}`
	req := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests", strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer fake")
	req.Header.Set("Idempotency-Key", "e2e-idem-"+t.Name())
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	if rec.Code != http.StatusAccepted {
		t.Fatalf("submit status=%d, want 202: %s", rec.Code, rec.Body.String())
	}
	var accepted httpapi.Accepted
	if err := json.Unmarshal(rec.Body.Bytes(), &accepted); err != nil {
		t.Fatalf("decode accepted: %v", err)
	}
	if accepted.Status != httpapi.StatusAccepted || accepted.ApprovalRequired {
		t.Fatalf("unexpected accepted: %+v", accepted)
	}

	// Get the request
	getReq := httptest.NewRequest(http.MethodGet, accepted.StatusURL, nil)
	getReq.Header.Set("Authorization", "Bearer fake")
	getRec := httptest.NewRecorder()
	h.ServeHTTP(getRec, getReq)
	if getRec.Code != http.StatusOK {
		t.Fatalf("get status=%d, want 200: %s", getRec.Code, getRec.Body.String())
	}
	var got httpapi.Request
	if err := json.Unmarshal(getRec.Body.Bytes(), &got); err != nil {
		t.Fatalf("decode request: %v", err)
	}
	if got.RequestID != accepted.RequestID {
		t.Fatalf("request_id=%q, want %q", got.RequestID, accepted.RequestID)
	}

	// Cancel the request
	cancelReq := httptest.NewRequest(http.MethodPost, accepted.StatusURL+"/cancel", nil)
	cancelReq.Header.Set("Content-Type", "application/json")
	cancelReq.Header.Set("Authorization", "Bearer fake")
	cancelRec := httptest.NewRecorder()
	h.ServeHTTP(cancelRec, cancelReq)
	if cancelRec.Code != http.StatusAccepted {
		t.Fatalf("cancel status=%d, want 202: %s", cancelRec.Code, cancelRec.Body.String())
	}
	var cancelled httpapi.CancellationAccepted
	if err := json.Unmarshal(cancelRec.Body.Bytes(), &cancelled); err != nil {
		t.Fatalf("decode cancelled: %v", err)
	}
	if cancelled.Status != httpapi.StatusCancelled {
		t.Fatalf("cancelled status=%q, want cancelled", cancelled.Status)
	}

	// Verify via store directly
	stored, err := store.Get(ctx, httpapi.Principal{Issuer: "https://issuer.example/auth/v1", Subject: "e2e-user"}.OwnerID(), accepted.RequestID)
	if err != nil || stored.Status != httpapi.StatusCancelled {
		t.Fatalf("stored status=%s err=%v", stored.Status, err)
	}
}

func TestE2EPostgresHealthAndReady(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	h, _ := e2ePostgresHandler(t, ctx)

	// Health should return 200 (store is up)
	healthReq := httptest.NewRequest(http.MethodGet, "/api/v1/health", nil)
	healthRec := httptest.NewRecorder()
	h.ServeHTTP(healthRec, healthReq)
	if healthRec.Code != http.StatusOK {
		t.Fatalf("health status=%d, want 200: %s", healthRec.Code, healthRec.Body.String())
	}

	// Ready should return 200
	readyReq := httptest.NewRequest(http.MethodGet, "/api/v1/ready", nil)
	readyRec := httptest.NewRecorder()
	h.ServeHTTP(readyRec, readyReq)
	if readyRec.Code != http.StatusOK {
		t.Fatalf("ready status=%d, want 200: %s", readyRec.Code, readyRec.Body.String())
	}
}

func TestE2EPostgresSharedClientHumanOwnerIsolation(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	store := e2ePostgresStore(t, ctx)

	authA := httpapi.Authenticator{Verifier: e2eFakeVerifier{principal: httpapi.Principal{
		Issuer: "https://issuer.example/auth/v1",
		Subject: "user-a",
		ClientID: "shared-client",
		Scopes:   map[string]bool{"intelligence:write": true, "intelligence:read": true},
	}}}
	authB := httpapi.Authenticator{Verifier: e2eFakeVerifier{principal: httpapi.Principal{
		Issuer: "https://issuer.example/auth/v1",
		Subject: "user-b",
		ClientID: "shared-client",
		Scopes:   map[string]bool{"intelligence:write": true, "intelligence:read": true},
	}}}
	hA := httpapi.NewHandler(store, authA, ratelimit.NewLimiter(100, 100), httpapi.MustTestValidator(), nil)
	hB := httpapi.NewHandler(store, authB, ratelimit.NewLimiter(100, 100), httpapi.MustTestValidator(), nil)

	// Submit as client-a
	body := `{"purpose":"cross client isolation","execution_mode":"analysis_only"}`
	submitReq := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests", strings.NewReader(body))
	submitReq.Header.Set("Content-Type", "application/json")
	submitReq.Header.Set("Authorization", "Bearer fake")
	submitReq.Header.Set("Idempotency-Key", "iso-key-"+t.Name())
	submitRec := httptest.NewRecorder()
	hA.ServeHTTP(submitRec, submitReq)
	if submitRec.Code != http.StatusAccepted {
		t.Fatalf("submit status=%d, want 202: %s", submitRec.Code, submitRec.Body.String())
	}
	var accepted httpapi.Accepted
	if err := json.Unmarshal(submitRec.Body.Bytes(), &accepted); err != nil {
		t.Fatalf("decode accepted: %v", err)
	}

	// Same OAuth client_id must not collapse two human subjects into one owner.
	submitReqB := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests", strings.NewReader(body))
	submitReqB.Header.Set("Content-Type", "application/json")
	submitReqB.Header.Set("Authorization", "Bearer fake")
	submitReqB.Header.Set("Idempotency-Key", "iso-key-"+t.Name())
	submitRecB := httptest.NewRecorder()
	hB.ServeHTTP(submitRecB, submitReqB)
	if submitRecB.Code != http.StatusAccepted {
		t.Fatalf("shared-client second submit status=%d, want 202: %s", submitRecB.Code, submitRecB.Body.String())
	}
	var acceptedB httpapi.Accepted
	if err := json.Unmarshal(submitRecB.Body.Bytes(), &acceptedB); err != nil {
		t.Fatalf("decode second accepted: %v", err)
	}
	if acceptedB.RequestID == accepted.RequestID {
		t.Fatal("different human subjects sharing client_id must not share idempotency records")
	}

	// User B tries to get user A's request -> 404
	getReq := httptest.NewRequest(http.MethodGet, accepted.StatusURL, nil)
	getReq.Header.Set("Authorization", "Bearer fake")
	getRec := httptest.NewRecorder()
	hB.ServeHTTP(getRec, getReq)
	if getRec.Code != http.StatusNotFound {
		t.Fatalf("cross-client get status=%d, want 404: %s", getRec.Code, getRec.Body.String())
	}

	// Client-a can still get its own request
	getRecA := httptest.NewRecorder()
	hA.ServeHTTP(getRecA, getReq)
	if getRecA.Code != http.StatusOK {
		t.Fatalf("owner get status=%d, want 200: %s", getRecA.Code, getRecA.Body.String())
	}
}


func TestE2EPostgresSharedClientHumanOwnerIsolationAcrossLifecycleEndpoints(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 45*time.Second)
	defer cancel()

	store := e2ePostgresStore(t, ctx)
	scopes := map[string]bool{"intelligence:read": true, "intelligence:write": true}
	principalA := httpapi.Principal{Issuer: "https://issuer.example/auth/v1", Subject: "lifecycle-user-a", ClientID: "shared-client", Scopes: scopes}
	principalB := httpapi.Principal{Issuer: "https://issuer.example/auth/v1", Subject: "lifecycle-user-b", ClientID: "shared-client", Scopes: scopes}

	newHandler := func(principal httpapi.Principal) http.Handler {
		registry := model.NewRegistry()
		if err := registry.Register(&mockProvider{id: "owner-isolation-provider"}); err != nil {
			t.Fatalf("register mock provider: %v", err)
		}
		orch := orchestrator.NewOrchestrator(
			classifier.NewRuleClassifier(),
			intctx.NewRuleBuilder(),
			planner.NewRulePlanner(),
			runtime.NewProcessor(registry, nil),
		)
		auth := httpapi.Authenticator{Verifier: e2eFakeVerifier{principal: principal}}
		return httpapi.NewHandler(store, auth, ratelimit.NewLimiter(100, 100), httpapi.MustTestValidator(), orch)
	}
	hA, hB := newHandler(principalA), newHandler(principalB)

	do := func(h http.Handler, method, path, body string) *httptest.ResponseRecorder {
		req := httptest.NewRequest(method, path, strings.NewReader(body))
		req.Header.Set("Authorization", "Bearer fake")
		req.Header.Set("Content-Type", "application/json")
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		return rec
	}

	body := `{"purpose":"human owner lifecycle isolation","execution_mode":"analysis_only","context_sources":[{"type":"repository","reference":"github.com/naeos/test"}],"desired_outputs":["trace"]}`
	submit := do(hA, http.MethodPost, "/api/v1/intelligence/requests", body)
	if submit.Code != http.StatusAccepted {
		t.Fatalf("submit status=%d, want 202: %s", submit.Code, submit.Body.String())
	}
	var accepted httpapi.Accepted
	if err := json.Unmarshal(submit.Body.Bytes(), &accepted); err != nil {
		t.Fatalf("decode accepted response: %v", err)
	}

	// A shared OAuth client_id must not grant user B access to user A's request.
	for _, tc := range []struct {
		name   string
		method string
		path   string
		body   string
	}{
		{name: "GET", method: http.MethodGet, path: accepted.StatusURL},
		{name: "CANCEL", method: http.MethodPost, path: accepted.StatusURL + "/cancel"},
		{name: "ANALYZE", method: http.MethodPost, path: accepted.StatusURL + "/analyze", body: `{}`},
	} {
		t.Run(tc.name, func(t *testing.T) {
			rec := do(hB, tc.method, tc.path, tc.body)
			if rec.Code != http.StatusNotFound {
				t.Fatalf("cross-owner %s status=%d, want 404: %s", tc.name, rec.Code, rec.Body.String())
			}
			var p struct { Code string `json:"code"` }
			if err := json.Unmarshal(rec.Body.Bytes(), &p); err != nil || p.Code != "RESOURCE_NOT_FOUND" {
				t.Fatalf("cross-owner %s response must be non-disclosing: code=%q err=%v", tc.name, p.Code, err)
			}
		})
	}

	ownerGet := do(hA, http.MethodGet, accepted.StatusURL, "")
	if ownerGet.Code != http.StatusOK {
		t.Fatalf("owner GET status=%d, want 200: %s", ownerGet.Code, ownerGet.Body.String())
	}
}

func TestE2EPostgresAnalyze(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	h, _ := e2ePostgresHandlerWithOrchestrator(t, ctx)

	// Submit a request
	body := `{"purpose":"Analyze repository architecture and technical debt","execution_mode":"analysis_only","context_sources":[{"type":"repository","reference":"github.com/owner/repo"}],"desired_outputs":["risk_summary"]}`
	submitReq := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests", strings.NewReader(body))
	submitReq.Header.Set("Content-Type", "application/json")
	submitReq.Header.Set("Authorization", "Bearer fake")
	submitReq.Header.Set("Idempotency-Key", "e2e-analyze-idem-1")
	submitRec := httptest.NewRecorder()
	h.ServeHTTP(submitRec, submitReq)
	if submitRec.Code != http.StatusAccepted {
		t.Fatalf("submit status=%d, want 202: %s", submitRec.Code, submitRec.Body.String())
	}
	var accepted httpapi.Accepted
	if err := json.Unmarshal(submitRec.Body.Bytes(), &accepted); err != nil {
		t.Fatalf("decode accepted: %v", err)
	}
	if accepted.RequestID == "" {
		t.Fatal("expected request_id in accepted response")
	}

	// Run analyze
	analyzeReq := httptest.NewRequest(http.MethodPost, accepted.StatusURL+"/analyze", strings.NewReader(`{}`))
	analyzeReq.Header.Set("Content-Type", "application/json")
	analyzeReq.Header.Set("Authorization", "Bearer fake")
	analyzeRec := httptest.NewRecorder()
	h.ServeHTTP(analyzeRec, analyzeReq)
	if analyzeRec.Code != http.StatusOK {
		t.Fatalf("analyze status=%d, want 200: %s", analyzeRec.Code, analyzeRec.Body.String())
	}
	var result map[string]any
	if err := json.Unmarshal(analyzeRec.Body.Bytes(), &result); err != nil {
		t.Fatalf("decode analyze result: %v", err)
	}
	if result["intent"] != "repository_analysis" {
		t.Errorf("intent=%v, want repository_analysis", result["intent"])
	}
	if result["request_id"] != accepted.RequestID {
		t.Errorf("request_id=%v, want %s", result["request_id"], accepted.RequestID)
	}
	plan, ok := result["plan"].(map[string]any)
	if !ok {
		t.Fatalf("plan not found in response: %v", result["plan"])
	}
	tasks, ok := plan["tasks"].([]any)
	if !ok || len(tasks) == 0 {
		t.Fatalf("plan.tasks missing or empty: %v", plan["tasks"])
	}
	runtimeResult, ok := result["runtime_result"].(map[string]any)
	if !ok {
		t.Fatalf("runtime_result not found in response: %v", result["runtime_result"])
	}
	if runtimeResult["allowed"] != true {
		t.Errorf("runtime_result.allowed=%v, want true", runtimeResult["allowed"])
	}
	policyDecision, ok := result["policy_decision"].(map[string]any)
	if !ok {
		t.Fatalf("policy_decision not found in response: %v", result["policy_decision"])
	}
	if policyDecision["allowed"] != true {
		t.Errorf("policy_decision.allowed=%v, want true", policyDecision["allowed"])
	}
	if _, ok := result["provenance"].(string); !ok {
		t.Errorf("provenance missing or not a string: %v", result["provenance"])
	}
}

func TestE2EPostgresAnalyzeNotFound(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	h, _ := e2ePostgresHandlerWithOrchestrator(t, ctx)

	analyzeReq := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests/does-not-exist/analyze", strings.NewReader(`{}`))
	analyzeReq.Header.Set("Content-Type", "application/json")
	analyzeReq.Header.Set("Authorization", "Bearer fake")
	analyzeRec := httptest.NewRecorder()
	h.ServeHTTP(analyzeRec, analyzeReq)
	if analyzeRec.Code != http.StatusNotFound {
		t.Fatalf("analyze notfound status=%d, want 404: %s", analyzeRec.Code, analyzeRec.Body.String())
	}
}

func TestE2EPostgresAnalyzeNoOrchestrator(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	h, _ := e2ePostgresHandler(t, ctx)

	body := `{"purpose":"no orchestrator","execution_mode":"analysis_only"}`
	submitReq := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests", strings.NewReader(body))
	submitReq.Header.Set("Content-Type", "application/json")
	submitReq.Header.Set("Authorization", "Bearer fake")
	submitReq.Header.Set("Idempotency-Key", "e2e-noorch-idem-1")
	submitRec := httptest.NewRecorder()
	h.ServeHTTP(submitRec, submitReq)
	if submitRec.Code != http.StatusAccepted {
		t.Fatalf("submit status=%d, want 202: %s", submitRec.Code, submitRec.Body.String())
	}
	var accepted httpapi.Accepted
	if err := json.Unmarshal(submitRec.Body.Bytes(), &accepted); err != nil {
		t.Fatalf("decode accepted: %v", err)
	}

	analyzeReq := httptest.NewRequest(http.MethodPost, accepted.StatusURL+"/analyze", strings.NewReader(`{}`))
	analyzeReq.Header.Set("Content-Type", "application/json")
	analyzeReq.Header.Set("Authorization", "Bearer fake")
	analyzeRec := httptest.NewRecorder()
	h.ServeHTTP(analyzeRec, analyzeReq)
	if analyzeRec.Code != http.StatusServiceUnavailable {
		t.Fatalf("analyze no orchestrator status=%d, want 503: %s", analyzeRec.Code, analyzeRec.Body.String())
	}
}

func TestE2EPostgresAnalyzeInvalidBody(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	h, _ := e2ePostgresHandlerWithOrchestrator(t, ctx)

	body := `{"purpose":"invalid body","execution_mode":"analysis_only"}`
	submitReq := httptest.NewRequest(http.MethodPost, "/api/v1/intelligence/requests", strings.NewReader(body))
	submitReq.Header.Set("Content-Type", "application/json")
	submitReq.Header.Set("Authorization", "Bearer fake")
	submitReq.Header.Set("Idempotency-Key", "e2e-invalidbody-idem-1")
	submitRec := httptest.NewRecorder()
	h.ServeHTTP(submitRec, submitReq)
	if submitRec.Code != http.StatusAccepted {
		t.Fatalf("submit status=%d, want 202: %s", submitRec.Code, submitRec.Body.String())
	}
	var accepted httpapi.Accepted
	if err := json.Unmarshal(submitRec.Body.Bytes(), &accepted); err != nil {
		t.Fatalf("decode accepted: %v", err)
	}

	analyzeReq := httptest.NewRequest(http.MethodPost, accepted.StatusURL+"/analyze", strings.NewReader(`not-json`))
	analyzeReq.Header.Set("Content-Type", "application/json")
	analyzeReq.Header.Set("Authorization", "Bearer fake")
	analyzeRec := httptest.NewRecorder()
	h.ServeHTTP(analyzeRec, analyzeReq)
	if analyzeRec.Code != http.StatusBadRequest {
		t.Fatalf("analyze invalid body status=%d, want 400: %s", analyzeRec.Code, analyzeRec.Body.String())
	}
}

type mockProvider struct {
	id string
}

func (m *mockProvider) ID() string { return m.id }
func (m *mockProvider) Generate(context.Context, model.Request) (model.Response, error) {
	return model.Response{ModelID: m.id, Text: "fake"}, nil
}
func (m *mockProvider) HealthCheck(context.Context) error { return nil }
func (m *mockProvider) Capabilities() []string            { return []string{"text"} }


func TestE2EPostgresSharedClientHumanOwnerIsolationAcrossLifecycleEndpoints(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 45*time.Second)
	defer cancel()

	store := e2ePostgresStore(t, ctx)
	scopes := map[string]bool{"intelligence:write": true, "intelligence:read": true, "intelligence:approve": true}
	principalA := httpapi.Principal{
		Issuer: "https://issuer.example/auth/v1", Subject: "http-user-a",
		ClientID: "shared-crm-web-client", Scopes: scopes,
	}
	principalB := httpapi.Principal{
		Issuer: "https://issuer.example/auth/v1", Subject: "http-user-b",
		ClientID: "shared-crm-web-client", Scopes: scopes,
	}
	newHandler := func(principal httpapi.Principal, withOrchestrator bool) http.Handler {
		var orch *orchestrator.Orchestrator
		if withOrchestrator {
			cl := classifier.NewRuleClassifier()
			cb := intctx.NewRuleBuilder()
			pl := planner.NewRulePlanner()
			reg := model.NewRegistry()
			if err := reg.Register(&mockProvider{id: "shared-owner-e2e-provider"}); err != nil {
				t.Fatalf("register mock provider: %v", err)
			}
			orch = orchestrator.NewOrchestrator(cl, cb, pl, runtime.NewProcessor(reg, nil))
		}
		auth := httpapi.Authenticator{Verifier: e2eFakeVerifier{principal: principal}}
		return httpapi.NewHandler(store, auth, ratelimit.NewLimiter(100, 100), httpapi.MustTestValidator(), orch)
	}
	hA := newHandler(principalA, true)
	hB := newHandler(principalB, true)

	do := func(h http.Handler, method, path, body, idem string) *httptest.ResponseRecorder {
		req := httptest.NewRequest(method, path, strings.NewReader(body))
		req.Header.Set("Authorization", "Bearer fake")
		req.Header.Set("Content-Type", "application/json")
		if idem != "" {
			req.Header.Set("Idempotency-Key", idem)
		}
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		return rec
	}
	submit := func(h http.Handler, body, key string) httpapi.Accepted {
		t.Helper()
		rec := do(h, http.MethodPost, "/api/v1/intelligence/requests", body, key)
		if rec.Code != http.StatusAccepted {
			t.Fatalf("submit status=%d, want 202: %s", rec.Code, rec.Body.String())
		}
		var accepted httpapi.Accepted
		if err := json.Unmarshal(rec.Body.Bytes(), &accepted); err != nil {
			t.Fatalf("decode accepted response: %v", err)
		}
		return accepted
	}

	// A and B share the same OAuth client_id but have different issuer-qualified subjects.
	// The same idempotency key must create independent records, not replay across users.
	analysisBody := `{"purpose":"shared client owner isolation","execution_mode":"analysis_only","context_sources":[{"type":"repository","reference":"github.com/naeos/test"}],"desired_outputs":["trace"]}`
	key := "shared-owner-idem-" + t.Name()
	requestA := submit(hA, analysisBody, key)
	requestB := submit(hB, analysisBody, key)
	if requestA.RequestID == requestB.RequestID {
		t.Fatal("different human subjects sharing one client_id must not share idempotency records")
	}
	replayA := do(hA, http.MethodPost, "/api/v1/intelligence/requests", analysisBody, key)
	if replayA.Code != http.StatusAccepted || replayA.Header().Get("Idempotency-Replayed") != "true" {
		t.Fatalf("same-owner replay status=%d replay-header=%q body=%s", replayA.Code, replayA.Header().Get("Idempotency-Replayed"), replayA.Body.String())
	}
	var replayed httpapi.Accepted
	if err := json.Unmarshal(replayA.Body.Bytes(), &replayed); err != nil || replayed.RequestID != requestA.RequestID {
		t.Fatalf("same-owner replay returned request=%q err=%v, want %q", replayed.RequestID, err, requestA.RequestID)
	}

	// Cross-owner GET, CANCEL, and ANALYZE must all be indistinguishable from missing.
	if rec := do(hB, http.MethodGet, requestA.StatusURL, "", ""); rec.Code != http.StatusNotFound {
		t.Fatalf("cross-owner GET status=%d, want 404: %s", rec.Code, rec.Body.String())
	}
	if rec := do(hB, http.MethodPost, requestA.StatusURL+"/cancel", "", ""); rec.Code != http.StatusNotFound {
		t.Fatalf("cross-owner CANCEL status=%d, want 404: %s", rec.Code, rec.Body.String())
	}
	if rec := do(hB, http.MethodPost, requestA.StatusURL+"/analyze", `{}`, ""); rec.Code != http.StatusNotFound {
		t.Fatalf("cross-owner ANALYZE status=%d, want 404: %s", rec.Code, rec.Body.String())
	}
	if rec := do(hA, http.MethodGet, requestA.StatusURL, "", ""); rec.Code != http.StatusOK {
		t.Fatalf("owner GET status=%d, want 200: %s", rec.Code, rec.Body.String())
	}

	// Governed submissions are durably staged for approval, not execution.
	governedBody := `{"purpose":"governed action owner isolation","execution_mode":"governed"}`
	governedRequestA := submit(hA, governedBody, key+"-governed")
	if governedRequestA.Status != httpapi.StatusRequiresApproval || !governedRequestA.ApprovalRequired {
		t.Fatalf("governed request must await approval: %+v", governedRequestA)
	}

	if rec := do(hA, http.MethodGet, requestA.StatusURL, "", ""); rec.Code != http.StatusOK {
		t.Fatalf("owner must retain access after rejected cross-owner lifecycle operations: status=%d body=%s", rec.Code, rec.Body.String())
	}
}
