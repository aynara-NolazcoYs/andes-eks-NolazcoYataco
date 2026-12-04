const express = require("express");
const { Pool } = require("pg");

const app = express();
app.use(express.json());
const appVersion = process.env.APP_VERSION || "v1.1.0";

const pool = new Pool({
  host: process.env.DB_HOST,
  port: Number(process.env.DB_PORT || 5432),
  database: process.env.DB_NAME,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
});

app.get("/api/health", async (_req, res) => {
  try {
    await pool.query("SELECT 1");
    res.json({ status: "ok", version: appVersion });
  } catch (error) {
    res.status(503).json({ status: "error", version: appVersion });
  }
});

app.get("/api/products", async (_req, res) => {
  const result = await pool.query(
    "SELECT id, name, price, created_at FROM products ORDER BY id DESC"
  );
  res.json({ version: appVersion, products: result.rows });
});

app.post("/api/products", async (req, res) => {
  const { name, price } = req.body;
  if (!name || !Number.isFinite(Number(price))) {
    return res.status(400).json({ error: "name and numeric price are required" });
  }
  const result = await pool.query(
    "INSERT INTO products(name, price) VALUES ($1, $2) RETURNING id, name, price",
    [name, Number(price)]
  );
  res.status(201).json({ version: appVersion, product: result.rows[0] });
});

async function init() {
  for (let attempt = 1; attempt <= 30; attempt += 1) {
    try {
      await pool.query(`
        CREATE TABLE IF NOT EXISTS products (
          id SERIAL PRIMARY KEY,
          name TEXT NOT NULL,
          price NUMERIC(12,2) NOT NULL,
          created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `);
      break;
    } catch (error) {
      if (attempt === 30) throw error;
      console.log(`Database not ready (attempt ${attempt}/30)`);
      await new Promise((resolve) => setTimeout(resolve, 2000));
    }
  }
  const port = Number(process.env.PORT || 3000);
  app.listen(port, "0.0.0.0", () => console.log(`API listening on ${port}`));
}

init().catch((error) => {
  console.error("API initialization failed", error);
  process.exit(1);
});
