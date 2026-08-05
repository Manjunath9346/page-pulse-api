from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
import uuid
import logging
import webbrowser
import threading
import uvicorn
from schemas import AuditRequest, AuditResponse, ErrorResponse
from services import audit_url, cache, semaphore
from middleware import check_rate_limit

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("page_pulse")

# Create the FastAPI app
app = FastAPI(title="Page Pulse", description="Built for Digital Heroes Training Task")

# --- API STATUS ENDPOINT (Contains the MANDATORY CREDIT LINE) ---
@app.get("/api")
async def api_status():
    return {
        "message": "Page Pulse API is running.",
        "credit": "Built for Digital Heroes Training Task",
        "link": "https://digitalheroesco.com"
    }

# --- MAIN AUDIT API ---
@app.post("/audit", response_model=AuditResponse, responses={400: {"model": ErrorResponse}, 429: {"model": ErrorResponse}})
async def audit_website(request: AuditRequest, req: Request):
    request_id = str(uuid.uuid4())
    client_ip = req.client.host
    
    check_rate_limit(client_ip)
    
    cache_key = str(request.url)
    if cache_key in cache:
        result = cache[cache_key]
        result["cached"] = True
        logger.info(f"Cache HIT: {request_id}")
        return result
    
    async with semaphore:
        result = await audit_url(str(request.url), request_id)
    
    if result.get("is_reachable", False):
        cache[cache_key] = result
    
    logger.info(f"Request {request_id} | URL: {result['url']} | Status: {result['status_code']}")
    return result

# --- ERROR HANDLER ---
# --- ERROR HANDLER ---
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "detail": exc.detail,  # Added for UI compatibility
            "code": exc.status_code
        }
    )

# --- WEB UI (WITH TOP 3 CHATGPT IMPROVEMENTS) ---
@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Page Pulse - Website Checker</title>
        <style>
            body { font-family: 'Segoe UI', Arial, sans-serif; max-width: 800px; margin: 30px auto; padding: 20px; background: #f0f2f5; }
            .container { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
            .header { display: flex; justify-content: space-between; align-items: center; }
            h1 { color: #1a1a2e; margin: 0; }
            .docs-btn { background: #6c757d; color: white; padding: 8px 16px; border-radius: 6px; text-decoration: none; font-size: 14px; }
            .docs-btn:hover { background: #5a6268; }
            .subtitle { color: #666; margin-top: 5px; }
            .section-title { font-weight: 600; color: #333; margin: 20px 0 10px 0; }
            .btn-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 15px 0; }
            .btn { padding: 8px 16px; border: none; border-radius: 6px; font-size: 14px; cursor: pointer; font-weight: 500; transition: 0.2s; }
            .btn:hover { transform: translateY(-1px); opacity: 0.9; }
            .btn-primary { background: #007bff; color: white; }
            .btn-success { background: #28a745; color: white; }
            .btn-warning { background: #fd7e14; color: white; }
            .btn-danger { background: #dc3545; color: white; }
            .btn-purple { background: #6f42c1; color: white; }
            .btn-secondary { background: #6c757d; color: white; }
            
            .manual-area { display: flex; gap: 10px; margin: 15px 0; }
            .manual-area input { flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 16px; }
            .manual-area input:focus { outline: none; border-color: #007bff; }
            
            #result { margin-top: 20px; display: none; }
            .result-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 15px; margin-top: 15px; }
            .result-card { background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #007bff; }
            .result-card .label { font-size: 11px; text-transform: uppercase; color: #6c757d; font-weight: 600; }
            .result-card .value { font-size: 18px; font-weight: 600; margin-top: 5px; word-break: break-all; }
            .status-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-weight: 600; font-size: 14px; }
            .status-ok { background: #d4edda; color: #155724; }
            .status-fail { background: #f8d7da; color: #721c24; }
            .status-cached { background: #fff3cd; color: #856404; }
            
            .loader { display: none; text-align: center; padding: 20px; }
            .spinner { border: 4px solid #f3f3f3; border-top: 4px solid #007bff; border-radius: 50%; width: 30px; height: 30px; animation: spin 1s linear infinite; margin: 0 auto; }
            @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
            
            .footer { margin-top: 30px; padding-top: 15px; border-top: 1px solid #eee; text-align: center; font-size: 12px; color: #888; }
            .footer a { color: #007bff; text-decoration: none; }
            .footer-tech { color: #aaa; margin-top: 4px; font-size: 11px; }
            
            .clear-btn { background: none; border: 1px solid #ddd; padding: 4px 12px; border-radius: 4px; cursor: pointer; font-size: 12px; margin-top: 10px; }
            .clear-btn:hover { background: #f8f9fa; }
            
            @media (max-width: 600px) { .header { flex-direction: column; align-items: start; gap: 10px; } .result-grid { grid-template-columns: 1fr 1fr; } }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div>
                    <h1>🚀 Page Pulse</h1>
                    <div class="subtitle">Website Health Checker</div>
                </div>
                <a href="/docs" target="_blank" class="docs-btn">📄 API Docs</a>
            </div>
            
            <div class="section-title">⚡ Quick Feature Tests</div>
            <div class="btn-row">
                <button class="btn btn-success" onclick="checkWebsite('https://google.com')">✅ Google</button>
                <button class="btn btn-success" onclick="checkWebsite('https://github.com')">✅ GitHub</button>
                <button class="btn btn-warning" onclick="testCache()">📦 Test Cache</button>
                <button class="btn btn-danger" onclick="testRateLimit()">🚫 Rate Limit</button>
                <button class="btn btn-purple" onclick="checkWebsite('not-a-url')">❌ Invalid</button>
                <button class="btn btn-secondary" onclick="checkWebsite('https://httpbin.org/delay/10')">🐢 Timeout</button>
            </div>

            <hr>
            
            <div class="section-title">🔍 Manual Website Check</div>
            <div class="manual-area">
                <input type="text" id="urlInput" placeholder="Enter URL (e.g., https://example.com)" value="https://google.com">
                <button class="btn btn-primary" onclick="manualCheck()">Check</button>
            </div>

            <div id="loader" class="loader">
                <div class="spinner"></div>
                <p style="margin-top: 10px; color: #666;">Checking website...</p>
            </div>

            <div id="result">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h3 style="margin: 0;">📊 Results</h3>
                    <button class="clear-btn" onclick="clearResults()">✕ Clear</button>
                </div>
                <div id="statusArea"></div>
                <div id="cardsArea" class="result-grid"></div>
            </div>

            <div class="footer">
                Built for <a href="https://digitalheroesco.com" target="_blank">Digital Heroes Training Task</a>
                <div class="footer-tech">FastAPI • Python • Async • Cache • Rate Limiting</div>
            </div>
        </div>

        <script>
            function showLoader(show) {
                document.getElementById('loader').style.display = show ? 'block' : 'none';
                document.getElementById('result').style.display = 'none';
            }

            function clearResults() {
                document.getElementById('result').style.display = 'none';
                document.getElementById('statusArea').innerHTML = '';
                document.getElementById('cardsArea').innerHTML = '';
            }

            function getStatusBadge(statusCode) {
                if (statusCode >= 200 && statusCode < 300) return 'status-ok';
                if (statusCode === 408 || statusCode >= 500) return 'status-fail';
                if (statusCode >= 300 && statusCode < 400) return 'status-cached';
                return 'status-fail';
            }

            function displayResult(data, statusCode) {
                document.getElementById('loader').style.display = 'none';
                const resultDiv = document.getElementById('result');
                const statusArea = document.getElementById('statusArea');
                const cardsArea = document.getElementById('cardsArea');
                
                resultDiv.style.display = 'block';
                cardsArea.innerHTML = '';
                statusArea.innerHTML = '';

                if (statusCode === 200) {
                    const isReachable = data.is_reachable;
                    const statusText = isReachable ? '✅ Reachable' : '❌ Unreachable';
                    const cacheStatus = data.cached ? '📦 Cached' : '🌐 Fresh';
                    
                    statusArea.innerHTML = `<div style="margin-bottom: 10px;"><span class="status-badge ${isReachable ? 'status-ok' : 'status-fail'}">${statusText}</span> <span class="status-badge ${data.cached ? 'status-cached' : 'status-ok'}">${cacheStatus}</span></div>`;
                    
                    const color = isReachable ? '#28a745' : '#dc3545';
                    const borderStyle = isReachable ? '4px solid #28a745' : '4px solid #dc3545';
                    if (data.cached) borderStyle = '4px solid #fd7e14';

                    cardsArea.innerHTML = `
                        <div class="result-card" style="border-left: ${borderStyle};">
                            <div class="label">Website</div>
                            <div class="value" style="font-size: 14px;">${data.url}</div>
                        </div>
                        <div class="result-card" style="border-left: ${borderStyle};">
                            <div class="label">Status Code</div>
                            <div class="value" style="color: ${color};">${data.status_code}</div>
                        </div>
                        <div class="result-card" style="border-left: ${borderStyle};">
                            <div class="label">Response Time</div>
                            <div class="value">${data.response_time_ms} ms</div>
                        </div>
                        <div class="result-card" style="border-left: ${borderStyle};">
                            <div class="label">Cached</div>
                            <div class="value">${data.cached ? '✅ Yes' : '❌ No'}</div>
                        </div>
                        <div class="result-card" style="border-left: ${borderStyle};">
                            <div class="label">Request ID</div>
                            <div class="value" style="font-size: 12px;">${data.request_id}</div>
                        </div>
                        <div class="result-card" style="border-left: ${borderStyle};">
                            <div class="label">Checked At</div>
                            <div class="value" style="font-size: 14px;">${new Date(data.timestamp).toLocaleString()}</div>
                        </div>
                    `;
                } else if (statusCode === 429) {
                    statusArea.innerHTML = `<span class="status-badge status-fail">🚫 Rate Limit Exceeded</span>`;
                    cardsArea.innerHTML = `<div class="result-card" style="border-left: 4px solid #dc3545;"><div class="label">Error</div><div class="value" style="font-size:14px; color:#dc3545;">${data.detail || 'Too many requests. Wait a moment.'}</div></div>`;
                } else if (statusCode === 422) {
                    statusArea.innerHTML = `<span class="status-badge status-fail">❌ Invalid URL</span>`;
                    cardsArea.innerHTML = `<div class="result-card" style="border-left: 4px solid #dc3545;"><div class="label">Error</div><div class="value" style="font-size:14px;">The URL format is invalid. Example: https://google.com</div></div>`;
                } else {
                    statusArea.innerHTML = `<span class="status-badge status-fail">❌ Error</span>`;
                    cardsArea.innerHTML = `<div class="result-card" style="border-left: 4px solid #dc3545;"><div class="label">Error</div><div class="value" style="font-size:14px;">${data.detail || JSON.stringify(data)}</div></div>`;
                }
            }

            async function checkWebsite(url) {
                if (!url || url.trim() === '') { alert('Please enter a URL!'); return; }
                showLoader(true);
                try {
                    const response = await fetch('/audit', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ url: url.trim() })
                    });
                    const data = await response.json();
                    displayResult(data, response.status);
                } catch (error) {
                    showLoader(false);
                    document.getElementById('result').style.display = 'block';
                    document.getElementById('statusArea').innerHTML = `<span class="status-badge status-fail">❌ Network Error</span>`;
                    document.getElementById('cardsArea').innerHTML = `<div class="result-card"><div class="label">Error</div><div class="value">Could not connect to server.</div></div>`;
                }
            }

            function manualCheck() {
                const url = document.getElementById('urlInput').value;
                checkWebsite(url);
            }

            async function testCache() {
                showLoader(true);
                document.getElementById('statusArea').innerHTML = '';
                document.getElementById('cardsArea').innerHTML = '';
                
                let response1 = await fetch('/audit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: 'https://google.com' }) });
                let data1 = await response1.json();
                await new Promise(resolve => setTimeout(resolve, 500));
                let response2 = await fetch('/audit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: 'https://google.com' }) });
                let data2 = await response2.json();

                showLoader(false);
                document.getElementById('result').style.display = 'block';
                document.getElementById('statusArea').innerHTML = `<span class="status-badge status-ok">📦 Cache Test Complete</span>`;
                document.getElementById('cardsArea').innerHTML = `
                    <div class="result-card"><div class="label">Attempt 1</div><div class="value" style="font-size:14px;">${data1.cached ? 'Cached' : 'Fresh'} (${data1.response_time_ms} ms)</div></div>
                    <div class="result-card"><div class="label">Attempt 2</div><div class="value" style="font-size:14px;">${data2.cached ? 'Cached' : 'Fresh'} (${data2.response_time_ms} ms)</div></div>
                    <div class="result-card" style="border-left: 4px solid ${data2.cached ? '#28a745' : '#dc3545'};"><div class="label">Result</div><div class="value" style="font-size:14px;">${data2.cached ? '✅ Cache is WORKING!' : '⚠️ Cache not working'}</div></div>
                `;
            }

            async function testRateLimit() {
                showLoader(true);
                document.getElementById('statusArea').innerHTML = '';
                document.getElementById('cardsArea').innerHTML = '';
                
                for (let i = 1; i <= 21; i++) {
                    let response = await fetch('/audit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: 'https://google.com' }) });
                    if (response.status === 429) {
                        let data = await response.json();
                        showLoader(false);
                        document.getElementById('result').style.display = 'block';
                        document.getElementById('statusArea').innerHTML = `<span class="status-badge status-fail">🚫 Rate Limit Exceeded</span>`;
                        document.getElementById('cardsArea').innerHTML = `
                            <div class="result-card"><div class="label">Blocked Request</div><div class="value" style="font-size:14px;">#${i}</div></div>
                            <div class="result-card" style="border-left: 4px solid #28a745;"><div class="label">Result</div><div class="value" style="font-size:14px;">✅ Rate Limiter is WORKING!</div></div>
                        `;
                        return;
                    }
                }
                showLoader(false);
                document.getElementById('result').style.display = 'block';
                document.getElementById('statusArea').innerHTML = `<span class="status-badge status-fail">⚠️ Rate limit not triggered</span>`;
            }

            document.getElementById('urlInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') manualCheck();
            });
        </script>
    </body>
    </html>
    """
    
# --- AUTO-OPEN BROWSER & RUN SERVER ---
if __name__ == "__main__":
    def open_browser():
        webbrowser.open("http://127.0.0.1:8000/")
    threading.Timer(1, open_browser).start()
    uvicorn.run(app, host="127.0.0.1", port=8001)