EMP=$(grep EMPLOYEE_API_KEY .env | cut -d= -f2)
SEC=$(grep SECURITY_API_KEY .env | cut -d= -f2)
URL=http://127.0.0.1:8000

send() {
  curl -s -m 10 $URL/api/submit -H "X-API-Key: $EMP" \
    -H "Content-Type: application/json" \
    -d "{\"employee_id\":\"$1\",\"session_id\":\"$1\",\"masked_prompt\":\"$2\"}"
  echo
}

send emp-01 "Project Falcon works with Supplier X."
send emp-02 "Project Falcon will launch in March."
curl -s -m 10 $URL/api/alerts -H "X-API-Key: $SEC"
echo
