// Serve server-rendered HTML snapshots to search/social crawlers; humans get the React app.
const BOT_UA = /googlebot|bingbot|yandex|baiduspider|duckduckbot|slurp|applebot|facebookexternalhit|twitterbot|linkedinbot|slackbot|discordbot|whatsapp|telegrambot|embedly|pinterest|redditbot|semrushbot|ahrefsbot|petalbot|gptbot|perplexitybot|claudebot|prerender/i;
const ROUTES = /^\/($|latest|discoveries|explained|trending|topics|sources|about|contact|science\/[^/]+|discoveries\/[^/]+|explained\/[^/]+)\/?$/;

module.exports = function (app) {
  app.use(async (req, res, next) => {
    const path = req.path;
    if (req.method !== "GET" || !BOT_UA.test(req.headers["user-agent"] || "") || !ROUTES.test(path)) return next();
    try {
      const r = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/prerender?path=${encodeURIComponent(path)}`);
      const html = await r.text();
      res.status(r.status).set({ "Content-Type": "text/html; charset=utf-8", "X-Prerendered": "1" }).send(html);
    } catch (e) {
      next();
    }
  });
};
