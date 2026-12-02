# Security boundaries

This increment is for loopback development. It has no identity, tenant isolation or production rate limiting. The API accepts bounded JSON, parses Python syntax without importing or executing it, and returns structural evidence without echoing source text. Uvicorn access logging is disabled in the documented commands. Source stays in process memory and there is no external provider or GitHub connection.

The parser shares the API process and can consume CPU or memory under repeated requests. Before taking remote repository input, move analysis to resource-limited workers, test adversarial inputs, and validate authorization, retention and egress controls.
