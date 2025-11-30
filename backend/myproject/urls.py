from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import os

def api_hello(request):
    return JsonResponse({"message": "Hello from Django backend!! O.o"})

@csrf_exempt
@require_http_methods(["POST"])
def api_fridge_query(request):
    try:
        data = json.loads(request.body)
        ingredients = data.get('ingredients', '')
        
        # Simulate AI model response (replace with actual AI integration)
        ai_response = generate_recipe_suggestion(ingredients)
        
        return JsonResponse({
            "success": True,
            "ingredients": ingredients,
            "suggestions": ai_response
        })
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def api_recipe_details(request):
    """Get detailed recipe information by name and ingredients"""
    try:
        data = json.loads(request.body)
        recipe_name = data.get('recipe_name', '')
        ingredients = data.get('ingredients', [])
        
        if not recipe_name:
            return JsonResponse({
                "success": False,
                "error": "Recipe name is required"
            }, status=400)
        
        # Find the best matching recipe
        recipe = find_best_recipe_match(recipe_name, ingredients)
        
        if recipe:
            return JsonResponse({
                "success": True,
                "recipe": recipe
            })
        else:
            return JsonResponse({
                "success": False,
                "error": "Recipe not found"
            }, status=404)
            
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=400)

def generate_recipe_suggestion(ingredients):
    """Generate recipe suggestions from structured JSON database"""
    # Load recipes from JSON file
    try:
        recipe_file_path = os.path.join(os.path.dirname(__file__), '..', 'recipes.json')
        with open(recipe_file_path, 'r', encoding='utf-8') as f:
            recipe_data = json.load(f)
        recipes = recipe_data['recipes']
    except Exception as e:
        print(f"Error loading recipes.json: {e}")
        # Fallback to basic recipes if file not found
        recipes = [
            {
                "name": "🍳 Mixed Dish",
                "ingredients": ["mixed", "ingredients"],
                "preparation": "Combine all ingredients in a pan and cook thoroughly"
            },
            {
                "name": "🥗 Fresh Salad",
                "ingredients": ["mixed", "ingredients"],
                "preparation": "Mix ingredients with dressing and serve fresh"
            },
            {
                "name": "🍲 Hearty Soup",
                "ingredients": ["mixed", "ingredients"],
                "preparation": "Boil ingredients together with broth until tender"
            }
        ]
    
    ingredient_list = [ing.strip().lower() for ing in ingredients.split(',')]
    matching_recipes = []
    
    # Find recipes that contain the user's ingredients
    for recipe in recipes:
        recipe_ingredients = [ing.lower() for ing in recipe['ingredients']]
        
        # Count how many user ingredients are in this recipe
        matching_count = sum(1 for user_ing in ingredient_list if user_ing in recipe_ingredients)
        
        # If recipe contains at least one user ingredient, add it to matches
        if matching_count > 0:
            matching_recipes.append({
                'recipe': recipe,
                'match_count': matching_count,
                'match_percentage': (matching_count / len(ingredient_list)) * 100
            })
    
    # Sort recipes by match count (best matches first)
    matching_recipes.sort(key=lambda x: (x['match_count'], x['match_percentage']), reverse=True)
    
    # Extract recipe names for the response
    suggestions = []
    for match in matching_recipes[:3]:  # Get top 3 matches
        recipe = match['recipe']
        # Create a descriptive string with name and brief info
        first_step = recipe['preparation']['steps'][0] if recipe['preparation']['steps'] else "Start cooking"
        suggestion = f"{recipe['name']}: {first_step}."
        suggestions.append(suggestion)
    
    # If no recipes found, return default suggestions
    if not suggestions:
        suggestions = [
            "🍳 Mixed Dish: Combine all ingredients in a pan and cook",
            "🥗 Fresh Salad: Mix ingredients with dressing",
            "🍲 Hearty Soup: Boil ingredients together with broth"
        ]
    
    return suggestions

def find_best_recipe_match(recipe_name, ingredients):
    """Find the best matching recipe from the database"""
    try:
        # Load recipes from JSON file
        recipe_file_path = os.path.join(os.path.dirname(__file__), '..', 'recipes.json')
        with open(recipe_file_path, 'r', encoding='utf-8') as f:
            recipe_data = json.load(f)
        recipes = recipe_data['recipes']
    except Exception as e:
        print(f"Error loading recipes.json: {e}")
        return None
    
    # Convert ingredients to lowercase for comparison
    ingredient_list = [ing.strip().lower() for ing in ingredients]
    recipe_name_lower = recipe_name.lower()
    
    # Find the best match by comparing recipe names
    best_match = None
    best_match_score = 0
    
    for recipe in recipes:
        # Calculate similarity score between recipe name and search name
        current_recipe_name_lower = recipe['name'].lower()
        
        # Simple matching: check if search name contains recipe name or vice versa
        score = 0
        if recipe_name_lower in current_recipe_name_lower or current_recipe_name_lower in recipe_name_lower:
            score = max(len(recipe_name_lower), len(current_recipe_name_lower))
        
        # Bonus for exact ingredient matches
        recipe_ingredients = [ing.lower() for ing in recipe['ingredients']]
        ingredient_matches = sum(1 for ing in ingredient_list if ing in recipe_ingredients)
        score += ingredient_matches * 2
        
        if score > best_match_score:
            best_match_score = score
            best_match = recipe
    
    return best_match if best_match_score > 0 else None

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/hello/', api_hello, name='api_hello'),
    path('api/fridge-query/', api_fridge_query, name='api_fridge_query'),
    path('api/recipe-details/', api_recipe_details, name='api_recipe_details'),
]
