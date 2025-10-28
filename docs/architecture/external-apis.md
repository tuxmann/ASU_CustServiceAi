# External APIs


## OpenAI API

- **Purpose:** Text embeddings generation and LLM response generation
- **Documentation:** https://platform.openai.com/docs/api-reference
- **Base URL(s):** `https://api.openai.com/v1`
- **Authentication:** Bearer token via `OPENAI_API_KEY` header
- **Rate Limits:** Tier-based (varies by account); typically 500 RPM for free tier, 5000+ for paid

**Key Endpoints Used:**
- `POST /embeddings` - Generate vector embeddings for document chunks during ingestion
- `POST /chat/completions` - Generate agent responses with streaming support

**Integration Notes:** 
- Use `stream=True` parameter for token-by-token streaming
- Implement retry logic with exponential backoff for rate limits (429 errors)
- Monitor token usage for cost optimization
- Consider caching embeddings to avoid regeneration



## AWS Bedrock API

- **Purpose:** Cost-effective LLM for query routing classification
- **Documentation:** https://docs.aws.amazon.com/bedrock/latest/userguide/
- **Base URL(s):** `https://bedrock-runtime.{region}.amazonaws.com`
- **Authentication:** AWS Signature V4 (boto3 handles automatically)
- **Rate Limits:** Model-dependent; Nova Lite typically 200+ RPM

**Key Endpoints Used:**
- `POST /model/{modelId}/invoke` - Invoke Nova Lite/Micro or Claude Haiku for routing decisions
- Model IDs: `amazon.nova-lite-v1:0`, `amazon.nova-micro-v1:0`, `anthropic.claude-3-haiku-20240307-v1:0`

**Integration Notes:**
- Use boto3 client for Python integration
- Configure AWS credentials via environment variables or IAM roles
- Routing prompts should be concise (minimize token usage)
- Fallback to OpenAI if Bedrock unavailable (graceful degradation)



