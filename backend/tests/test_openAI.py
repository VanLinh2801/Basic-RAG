from openai import OpenAI

client = OpenAI(
  api_key=
)

response = client.responses.create(
  model="gpt-5-nano",
  input="just say ok",
  store=True,
)

print(response.output_text);