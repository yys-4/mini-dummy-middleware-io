const tracker = require('@middleware.io/node-apm');

const accessToken = process.env.MW_API_KEY;
if (!accessToken) {
  console.warn('MW_API_KEY is not set; Middleware telemetry will not be delivered.');
}

tracker.track({
  serviceName: process.env.MW_SERVICE_NAME || 'frontend',
  accessToken,
  target: process.env.MW_TARGET,
  projectName: process.env.MW_PROJECT_NAME || 'order-demo',
  consoleExporter: process.env.MW_CONSOLE_EXPORTER === 'true',
  customResourceAttributes: {
    'app.tier': 'frontend'
  }
});

const express = require('express');
const axios = require('axios');

const app = express();
app.use(express.json());

const WORKER_URL = process.env.WORKER_URL || 'http://worker:5000/process';
const PORT = process.env.PORT || 3000;

app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'frontend' });
});

// Simple synthetic slow endpoint
app.get('/slow', async (_req, res) => {
  const wait = Math.random() * 1200 + 300;
  await new Promise((r) => setTimeout(r, wait));
  tracker.warn(`slow endpoint delay=${Math.round(wait)}ms`);
  res.json({ status: 'slow', delay_ms: Math.round(wait) });
});

// Forced error endpoint to generate traces/logs with exceptions
app.get('/boom', (_req, res) => {
  tracker.error('boom endpoint triggered');
  res.status(500).json({ error: 'boom', message: 'intentional error for demo' });
});

app.post('/order', async (req, res) => {
  const body = req.body || {};
  const item = body.item || 'widget';
  const quantity = Number(body.quantity || 1);
  const orderId = body.orderId || `ord-${Date.now()}`;

  try {
    const response = await axios.post(WORKER_URL, {
      orderId,
      item,
      quantity,
      source: 'frontend',
      region: body.region
    });
    res.json({ forwarded_to: WORKER_URL, worker_response: response.data });
  } catch (err) {
    console.error('Failed to process order', err.message);
    res.status(500).json({ error: 'order_failed', detail: err.message });
  }
});

app.listen(PORT, () => {
  console.log(`Frontend listening on ${PORT}`);
});
