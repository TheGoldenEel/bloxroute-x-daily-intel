const fs = require("fs");
const path = require("path");
const { config } = require("./config");

const DB_FILE = path.join(config.dataDir, "db.json");

function ensureStorage() {
  fs.mkdirSync(config.dataDir, { recursive: true });
  if (!fs.existsSync(DB_FILE)) {
    const seed = {
      tweets: [],
      dailyBriefs: [],
      recommendations: []
    };
    fs.writeFileSync(DB_FILE, JSON.stringify(seed, null, 2), "utf8");
  }
}

function readDb() {
  ensureStorage();
  return JSON.parse(fs.readFileSync(DB_FILE, "utf8"));
}

function writeDb(db) {
  ensureStorage();
  fs.writeFileSync(DB_FILE, JSON.stringify(db, null, 2), "utf8");
}

module.exports = {
  readDb,
  writeDb
};
