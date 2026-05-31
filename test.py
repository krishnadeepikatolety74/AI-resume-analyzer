import google.generativeai as genai

API_KEY = "AQ.Ab8RN6JFN0kLGHILYdwp83LbbCqmxAGztSMC9g2Z6JfheZzgSQ"

genai.configure(api_key=API_KEY)

models = genai.list_models()

for m in models:
    print(m.name)