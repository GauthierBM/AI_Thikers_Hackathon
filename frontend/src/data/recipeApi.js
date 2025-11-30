/**
 * Recipe API utilities for fetching recipe data from backend
 * Replaces local JSON file with backend API calls
 */

/**
 * @typedef {Object} Recipe
 * @property {string} id - Recipe ID
 * @property {string} name - Recipe name
 * @property {string[]} ingredients - List of ingredients
 * @property {Object.<string, string|undefined>} quantities - Ingredient quantities
 * @property {Object} preparation - Preparation information
 * @property {string[]} preparation.steps - Preparation steps
 * @property {string} preparation.total_time - Total cooking time
 * @property {string} preparation.difficulty - Difficulty level
 */

/**
 * Fetch detailed recipe information from backend API
 * @param {string} recipeName - Name of the recipe to fetch
 * @param {string[]} ingredients - List of available ingredients for matching
 * @returns {Promise<Recipe|null>} Recipe object or null if not found
 */
export async function getRecipeDetails(recipeName, ingredients) {
	try {
		console.log('API: Fetching recipe details for:', recipeName, 'with ingredients:', ingredients);
		
		const response = await fetch('http://localhost:8000/api/recipe-details/', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
			},
			body: JSON.stringify({
				recipe_name: recipeName,
				ingredients: ingredients
			})
		});

		const data = await response.json();
		
		console.log('API: Response received:', data);
		
		if (data.success && data.recipe) {
			return data.recipe;
		} else {
			console.warn('Recipe not found:', data.error);
			return null;
		}
	} catch (error) {
		console.error('Error fetching recipe details:', error);
		return null;
	}
}

/**
 * Get recipes for ingredients (kept for backward compatibility)
 * Note: This function now returns an empty array since we don't have local data
 * Use getRecipeDetails for individual recipe lookups
 * @param {string[]} ingredients - List of ingredients
 * @returns {Promise<Recipe[]>} Empty array (function deprecated)
 */
export async function getRecipesForIngredients(ingredients) {
	// This function is deprecated since we moved to backend-only architecture
	// Individual recipes should be fetched using getRecipeDetails
	console.warn('getRecipesForIngredients is deprecated. Use getRecipeDetails for individual recipe lookups.');
	return [];
}

/**
 * Get ingredient emoji mapping (kept for UI purposes)
 * @param {string} ingredient - Ingredient name
 * @returns {string} Emoji for the ingredient
 */
export function getIngredientEmoji(ingredient) {
	const lowerIngredient = ingredient.toLowerCase().trim();
	
	// Enhanced emoji mapping with index signature
	/** @type {Object.<string, string>} */
	const ingredientToEmoji = {
		// Vegetables
		'tomato': '🍅', 'potato': '🥔', 'carrot': '🥕', 'onion': '🧅', 'garlic': '🧄',
		'lettuce': '🥬', 'cucumber': '🥒', 'pepper': '🫑', 'broccoli': '🥦', 'corn': '🌽',
		'mushroom': '🍄', 'avocado': '🥑', 'spinach': '🥬', 'celery': '🥬', 'cabbage': '🥬',
		'cauliflower': '🥦', 'asparagus': '🥦', 'zucchini': '🥒',
		
		// Fruits
		'apple': '🍎', 'banana': '🍌', 'orange': '🍊', 'lemon': '🍋', 'lime': '🍈',
		'grape': '🍇', 'strawberry': '🍓', 'blueberry': '🫐', 'watermelon': '🍉', 'pineapple': '🍍',
		'mango': '🥭', 'peach': '🍑', 'cherry': '🍒', 'kiwi': '🥝', 'pear': '🍐',
		
		// Proteins
		'chicken': '🍗', 'beef': '🥩', 'pork': '🥓', 'bacon': '🥓', 'fish': '🐟',
		'salmon': '🍣', 'shrimp': '🍤', 'egg': '🥚', 'tofu': '🧈', 'turkey': '🦃',
		
		// Dairy
		'milk': '🥛', 'cheese': '🧀', 'butter': '🧈', 'yogurt': '🥛', 'cream': '🥛',
		
		// Grains & Breads
		'bread': '🍞', 'rice': '🍚', 'pasta': '🍝', 'noodle': '🍜', 'cereal': '🥣',
		'oatmeal': '🥣', 'flour': '🌾', 'oats': '🌾',
		
		// Condiments & Spices
		'salt': '🧂', 'sugar': '🍚', 'honey': '🍯', 'oil': '🫒', 'vinegar': '🫒',
		'sauce': '🍶', 'ketchup': '🍶', 'mustard': '🍶', 'mayo': '🍶', 'soy sauce': '🍶',
		
		// Other
		'pizza': '🍕', 'burger': '🍔', 'sandwich': '🥪', 'salad': '🥗', 'soup': '🍲',
		'sushi': '🍱', 'taco': '🌮', 'burrito': '🌯', 'dumpling': '🥟'
	};
	
	// Check for exact matches first
	if (/** @type {Object.<string, string>} */ (ingredientToEmoji)[lowerIngredient]) {
		return /** @type {Object.<string, string>} */ (ingredientToEmoji)[lowerIngredient];
	}
	
	// Check for partial matches
	for (const [key, emoji] of Object.entries(ingredientToEmoji)) {
		if (lowerIngredient.includes(key) || key.includes(lowerIngredient)) {
			return emoji;
		}
	}
	
	// Category-based fallbacks
	if (lowerIngredient.includes('vegetable') || lowerIngredient.includes('veg')) return '🥬';
	if (lowerIngredient.includes('fruit')) return '🍎';
	if (lowerIngredient.includes('meat') || lowerIngredient.includes('protein')) return '🥩';
	if (lowerIngredient.includes('dairy')) return '🧀';
	if (lowerIngredient.includes('grain') || lowerIngredient.includes('carb')) return '🍞';
	if (lowerIngredient.includes('drink') || lowerIngredient.includes('beverage')) return '🥤';
	if (lowerIngredient.includes('spice') || lowerIngredient.includes('herb')) return '🌿';
	if (lowerIngredient.includes('nut') || lowerIngredient.includes('seed')) return '🌰';
	
	return '🍽️'; // Default food emoji
}
