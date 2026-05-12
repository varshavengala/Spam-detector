const http = require('http');

const PORT = 8001;

const THREAT_TEMPLATES = [
    {
        prediction: "Phishing",
        category: "Social Engineering",
        tokens: [
            { text: "immediately", importance: 0.95 },
            { text: "urgent", importance: 0.88 },
            { text: "verify", importance: 0.72 }
        ],
        model: "PhishNet v3.2.1"
    },
    {
        prediction: "Spam",
        category: "Bulk Advertisement",
        tokens: [
            { text: "prize", importance: 0.82 },
            { text: "winner", importance: 0.75 },
            { text: "congratulations", importance: 0.61 }
        ],
        model: "SpamShield v2.1"
    },
    {
        prediction: "Malware",
        category: "Trojan Downloader",
        tokens: [
            { text: "exe", importance: 0.98 },
            { text: "install", importance: 0.92 },
            { text: "payload", importance: 0.85 }
        ],
        model: "DeepScan AI"
    },
    {
        prediction: "Fraud",
        category: "Financial Scam",
        tokens: [
            { text: "bank", importance: 0.85 },
            { text: "transfer", importance: 0.78 },
            { text: "account", importance: 0.65 }
        ],
        model: "FraudGuardian Pro"
    }
];

const RECENT_THREATS = [
    { id: 'TH-5021', type: 'Phishing', target: 'finance-team@acme.com', severity: 'critical', time: '1 min ago', status: 'blocked' },
    { id: 'TH-5020', type: 'Spam', target: 'marketing-list-72', severity: 'low', time: '3 min ago', status: 'blocked' },
    { id: 'TH-5019', type: 'Malware', target: 'remote-worker-04', severity: 'high', time: '7 min ago', status: 'investigating' },
    { id: 'TH-5018', type: 'Fraud', target: 'billing-portal-v2', severity: 'critical', time: '10 min ago', status: 'blocked' },
    { id: 'TH-5017', type: 'Phishing', target: 'hr-portal-login', severity: 'high', time: '15 min ago', status: 'resolved' },
];

const requestHandler = (req, res) => {
    // Add CORS headers
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

    if (req.method === 'OPTIONS') {
        res.writeHead(204);
        res.end();
        return;
    }

    if (req.url === '/') {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ name: "CyberShield AI API (Mock)", version: "1.1.0", docs: "/docs" }));
        return;
    }

    if (req.url === '/api/v1/health') {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ status: "healthy", services: ["detection", "threats", "models", "system"] }));
        return;
    }

    if (req.url === '/api/v1/threats') {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(RECENT_THREATS));
        return;
    }

    if (req.url === '/api/v1/bulk' && req.method === 'POST') {
        // Mock bulk processing
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
            status: "completed",
            total_records: 1250,
            threats_found: 42,
            risk_summary: { high: 12, medium: 20, low: 10 },
            processing_time: "1.2s"
        }));
        return;
    }

    if (req.url === '/api/v1/detect' && req.method === 'POST') {
        const isMultipart = req.headers['content-type']?.includes('multipart/form-data');
        
        const sendResult = (inputData = {}) => {
            const template = THREAT_TEMPLATES[Math.floor(Math.random() * THREAT_TEMPLATES.length)];
            const result = {
                id: "det_" + Math.random().toString(36).substr(2, 8),
                prediction: template.prediction,
                confidence: parseFloat((90 + Math.random() * 9).toFixed(1)),
                riskScore: Math.floor(80 + Math.random() * 18),
                category: template.category,
                tokens: template.tokens.map(t => ({
                    text: t.text,
                    importance: parseFloat((t.importance - 0.05 + Math.random() * 0.1).toFixed(2))
                })),
                details: [
                    { label: "Model", value: template.model },
                    { label: "Inference Time", value: `${Math.floor(Math.random() * 10 + 5)}ms` },
                    { label: "Language", value: "English" },
                    { label: "Source", value: isMultipart ? "Binary Upload" : "Direct Input" }
                ],
                model: template.model.toLowerCase().replace(' ', '-'),
                latency_ms: Math.floor(Math.random() * 10 + 5)
            };
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(result));
        };

        if (isMultipart) {
            // Pre-emptively end for multipart to simulate processing without buffer parsing
            setTimeout(() => sendResult({ type: 'file' }), 800);
        } else {
            let body = '';
            req.on('data', chunk => { body += chunk.toString(); });
            req.on('end', () => {
                try {
                    const data = JSON.parse(body);
                    sendResult(data);
                } catch (e) {
                    res.writeHead(400, { 'Content-Type': 'application/json' });
                    res.end(JSON.stringify({ error: "Invalid JSON" }));
                }
            });
        }
        return;
    }

    res.writeHead(404, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ error: "Not Found" }));
};

const server = http.createServer(requestHandler);

server.listen(PORT, (err) => {
    if (err) {
        return console.log('something bad happened', err);
    }
    console.log(`Mock server is listening on ${PORT}`);
});
