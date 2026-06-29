from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
import google.generativeai as genai

@csrf_exempt
def chat_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            
            if not message:
                return JsonResponse({'error': 'Message is empty'}, status=400)
            
            if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == 'your-gemini-api-key':
                # Mock response if API key is not set
                return JsonResponse({
                    'response': "Hello! I am the OrganicMart assistant. (Mock Mode: Please configure GEMINI_API_KEY in .env to enable real AI responses.)"
                })

            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"You are a helpful customer support assistant for OrganicMart, an e-commerce platform selling organic products. Answer the customer concisely and politely. Customer says: {message}"
            
            response = model.generate_content(prompt)
            
            return JsonResponse({'response': response.text})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request'}, status=400)
