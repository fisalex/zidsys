# ZIDSYS Auth Testing

Admin: admin@zidsys.me / ZidsysAdmin2026!

## API test
curl -s -X POST http://localhost:8001/api/auth/login -H "Content-Type: application/json" -d '{"email":"admin@zidsys.me","password":"ZidsysAdmin2026!"}'
# -> { token, user }

TOKEN=<token from above>
curl -s http://localhost:8001/api/auth/me -H "Authorization: Bearer $TOKEN"
curl -s http://localhost:8001/api/admin/stats -H "Authorization: Bearer $TOKEN"

## Public
curl -s http://localhost:8001/api/categories
curl -s http://localhost:8001/api/articles/featured
curl -s "http://localhost:8001/api/articles?section=discoveries&limit=6"
curl -s http://localhost:8001/api/trends
