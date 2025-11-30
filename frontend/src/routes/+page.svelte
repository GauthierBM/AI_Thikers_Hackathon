<script>
	import '../app.css';
	import EmojiPicker from '../components/EmojiPicker.svelte';
	import CustomEmojiGenerator from '../components/CustomEmojiGenerator.svelte';
	import ChefBattle from '../components/ChefBattle.svelte';
	import { getRecipeDetails, getIngredientEmoji } from '../data/recipeApi.js';
	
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
	
	let message = '';
	let loading = false;
	let query = '';
	/** @type {Array<{text: string, emoji: string, id: number}>} */
	let suggestions = [];
	let isLoadingSuggestions = false;
	/** @type {string[]} */
	let recipeSuggestions = [];
	let isAiLoading = false;
	let showEmojiPicker = false;
	let showCustomGenerator = false;
	let showChefBattle = false;
	
	// Recipe info modal state
	let showRecipeInfo = false;
	/** @type {Recipe|null} */
	let selectedRecipe = null;
	/** @type {string[]} */
	let selectedRecipeIngredients = [];

	// Popular food emojis for the picker
	const popularFoodEmojis = [
		'🍎', '🍌', '🍊', '🍋', '🍇', '🍓', '🫐', '🍉', '🍑', '🥝',
		'🍅', '🥥', '🥑', '🍆', '🥔', '🥕', '🌽', '🌶️', '🥒', '🥬',
		'🥦', '🧄', '🧅', '🍄', '🥜', '🌰', '🍞', '🥐', '🥖', '🥨',
		'🧀', '🥚', '🍳', '🥓', '🥩', '🍗', '🍖', '🌭', '🍔', '🍟',
		'🍕', '🥪', '🌮', '🌯', '🥗', '🥘', '🥫', '🍝', '🍜', '🍲',
		'🍛', '🍣', '🍱', '🥟', '🍤', '🍙', '🍚', '🍘', '🍥', '🥠',
		'🥮', '🍢', '🍡', '🍧', '🍨', '🍦', '🥧', '🧁', '🍰', '🎂',
		'🍮', '🍭', '🍬', '🍫', '🍿', '🍩', '🍪', '🌰', '🥜', '🍯',
		'🥛', '🍼', '☕', '🫖', '🍵', '🍶', '🍾', '🍷', '🍸', '🍹',
		'🍺', '🍻', '🥂', '🥃', '🥤', '🧋', '🧃', '🧉', '🧊', '🥢',
		'🍽️', '🍴', '🥄', '🔪', '🏺'
	];

	async function fetchMessage() {
		loading = true;
		try {
			const response = await fetch('http://localhost:8000/api/hello/');
			const data = await response.json();
			message = data.message;
		} catch (/** @type {unknown} */ error) {
			message = 'Error connecting to backend: ' + (error instanceof Error ? error.message : String(error));
		} finally {
			loading = false;
		}
	}

	async function handleQuery() {
		if (!query.trim()) return;
		
		// Get enhanced emoji suggestion
		const emoji = getIngredientEmoji(query.trim());
		suggestions = [...suggestions, { text: query.trim(), emoji, id: Date.now() }];
		
		// Generate recipes based on ALL selected ingredients
		await generateRecipesFromSelectedIngredients();
		
		query = '';
	}

	async function generateRecipesFromSelectedIngredients() {
		if (suggestions.length === 0) return;
		
		// Extract all ingredient texts from suggestions
		const allIngredients = suggestions.map(s => s.text).join(', ');
		
		// Call AI model with all ingredients
		isAiLoading = true;
		try {
			const response = await fetch('http://localhost:8000/api/fridge-query/', {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({ ingredients: allIngredients })
			});
			
			const data = await response.json();
			if (data.success) {
				recipeSuggestions = data.suggestions;
			} else {
				console.log('AI query error:', data.error);
			}
		} catch (error) {
			console.log('AI query error:', error);
		} finally {
			isAiLoading = false;
		}
	}

	function handleKeyPress(/** @type {KeyboardEvent} */ event) {
		if (event.key === 'Enter') {
			handleQuery();
		}
	}

	function removeSuggestion(/** @type {number} */ id) {
		suggestions = suggestions.filter(s => s.id !== id);
		
		// Regenerate recipes based on remaining ingredients
		if (suggestions.length > 0) {
			generateRecipesFromSelectedIngredients();
		} else {
			// Clear recipes if no ingredients left
			recipeSuggestions = [];
		}
	}
	
	async function openRecipeInfo(/** @type {string} */ recipeName, /** @type {string[]} */ ingredients) {
		try {
			console.log('Opening recipe info for:', recipeName, 'with ingredients:', ingredients);
			
			// Extract just the recipe name from the AI suggestion format
			// AI suggestions are like "🍗 Chicken Stir-Fry: Cut chicken into bite-sized pieces."
			// We need just "🍗 Chicken Stir-Fry" for the API
			const cleanRecipeName = recipeName.split(':')[0].trim();
			
			console.log('Clean recipe name for API:', cleanRecipeName);
			
			// Fetch recipe details from backend API
			const recipe = await getRecipeDetails(cleanRecipeName, ingredients);
			
			console.log('Recipe details received:', recipe);
			
			selectedRecipe = recipe;
			selectedRecipeIngredients = ingredients;
			showRecipeInfo = true;
		} catch (error) {
			console.error('Error opening recipe info:', error);
			// Show error message to user
			alert('Could not load recipe details. Please try again.');
		}
	}
	
	function closeRecipeInfo() {
		showRecipeInfo = false;
		selectedRecipe = null;
		selectedRecipeIngredients = [];
	}

	function addCustomEmoji(/** @type {string} */ emoji) {
		if (query.trim()) {
			suggestions = [...suggestions, { text: query.trim(), emoji, id: Date.now() }];
			query = '';
			
			// Generate recipes based on ALL selected ingredients
			generateRecipesFromSelectedIngredients();
		}
	}

	function handleCustomEmojiGenerated(/** @type {string} */ customEmoji) {
		if (query.trim()) {
			suggestions = [...suggestions, { text: query.trim(), emoji: customEmoji, id: Date.now() }];
			query = '';
			
			// Generate recipes based on ALL selected ingredients
			generateRecipesFromSelectedIngredients();
		}
	}

	fetchMessage();
</script>

<svelte:head>
	<title>Fridge Ingredient Query App</title>
	<meta name="description" content="Query your fridge ingredients and get recipe suggestions" />
</svelte:head>

<main class="container">
	<h1>🍳 Fridge Ingredient Query</h1>
	
	<p style="color: rgba(255, 255, 255, 0.8); text-align: center; font-size: 1.1rem; margin-bottom: 2rem;">
		Enter what you have in your fridge and get recipe suggestions!
	</p>

	<!-- Query Bar Section -->
	<div class="card">
		<h2 style="color: rgba(255, 255, 255, 0.95); margin-bottom: 1rem;">🔍 What ingredients do you have?</h2>
		
		<p style="color: var(--md-on-surface-variant); margin-bottom: 1.5rem;">
			Type an ingredient and press Enter, or click the emoji button to choose a custom emoji
		</p>
		
		<div style="display: flex; gap: 0.75rem; align-items: stretch;">
			<input 
				type="text" 
				bind:value={query} 
				placeholder="e.g., tomato, chicken, rice..."
				on:keypress={handleKeyPress}
				style="flex: 1;"
			/>
			<button 
				type="button"
				class="emoji-picker-btn"
				on:click={() => showEmojiPicker = true}
				title="Choose emoji"
				disabled={!query.trim()}
			>
				😊
			</button>
			<button 
				type="button"
				class="custom-emoji-btn"
				on:click={() => showCustomGenerator = true}
				title="Create custom emoji"
				disabled={!query.trim()}
			>
				🎨
			</button>
			<button type="button" class="button" on:click={handleQuery} disabled={!query.trim()}>
				Add Ingredient
			</button>
		</div>
	{#if suggestions.length > 0}
		<div class="card">
			<h2 style="color: rgba(255, 255, 255, 0.95); margin-bottom: 1rem;">📝 Your Ingredients</h2>
			
			<div style="display: flex; flex-wrap: wrap; gap: 0.75rem;">
				{#each suggestions as suggestion (suggestion.id)}
					<button 
						type="button"
						class="ingredient-pill"
						style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem 1rem; background: rgba(255, 255, 255, 0.15); border-radius: 25px; border: 1px solid rgba(255, 255, 255, 0.2); cursor: pointer; transition: all 0.3s ease; color: rgba(255, 255, 255, 0.9); font-size: 0.9rem;"
						on:click={() => removeSuggestion(suggestion.id)}
						aria-label={`Remove ${suggestion.text} ingredient`}
						title="Click to remove"
					>
						<span style="font-size: 1.2rem;">{suggestion.emoji}</span>
						<span>{suggestion.text}</span>
						<span style="color: rgba(255, 255, 255, 0.6); font-size: 0.8rem; margin-left: 0.25rem;">✕</span>
					</button>
				{/each}
			</div>
			
			<!-- AI Loading State -->
			{#if isAiLoading}
				<div style="margin-top: 1.5rem; padding: 1rem; background: rgba(59, 130, 246, 0.1); border-radius: 12px; border: 1px solid rgba(59, 130, 246, 0.3);">
					<div style="display: flex; align-items: center; gap: 0.5rem;">
						<div class="loading"></div>
						<p style="color: rgba(255, 255, 255, 0.9); margin: 0;">
							🤖 AI is analyzing your ingredients to suggest recipes...
						</p>
					</div>
				</div>
			{:else if recipeSuggestions.length > 0}
				<!-- Recipe Suggestions -->
				<div style="margin-top: 1.5rem;">
					<h3 style="color: rgba(255, 255, 255, 0.95); margin-bottom: 1rem;">
					🍳 Recipe Suggestions 
					<span style="color: rgba(255, 255, 255, 0.7); font-size: 0.9rem; font-weight: normal;">
						(based on {suggestions.length} ingredient{suggestions.length !== 1 ? 's' : ''})
					</span>
				</h3>
					<div style="display: grid; gap: 1rem;">
						{#each recipeSuggestions as recipe, index}
							<div 
								style="padding: 1rem; background: rgba(16, 185, 129, 0.1); border-radius: 12px; border: 1px solid rgba(16, 185, 129, 0.3); transition: all 0.3s ease;"
								class="recipe-card"
							>
								<div style="display: flex; align-items: start; gap: 0.75rem;">
									<span style="font-size: 1.5rem; margin-top: 0.25rem;">🍽️</span>
									<div style="flex: 1; display: flex; align-items: center; justify-content: space-between;">
										<p style="color: rgba(255, 255, 255, 0.95); margin: 0; line-height: 1.5;">
											{recipe}
										</p>
										<button 
											class="recipe-info-btn" 
											on:click={() => openRecipeInfo(recipe, /** @type {string[]} */ (suggestions.map(s => s.text)))} 
											title="View recipe details"
											style="background: transparent; border: none; color: rgb(16, 185, 129); cursor: pointer; font-size: 1rem; padding: 0.25rem; margin-left: 0.5rem; border-radius: 4px; transition: all 0.2s ease;"
										>
											ℹ️
										</button>
									</div>
								</div>
							</div>
						{/each}
					</div>
				</div>
			{:else}
				<!-- No Suggestions -->
				<div style="margin-top: 1.5rem; padding: 1rem; background: rgba(245, 158, 11, 0.1); border-radius: 12px; border: 1px solid rgba(245, 158, 11, 0.3);">
					<p style="color: rgba(255, 255, 255, 0.9); margin: 0;">
						💡 Add more ingredients to get better recipe suggestions!
					</p>
				</div>
			{/if}
		</div>
	{/if}

	<!-- Chef Battle Section -->
	<div class="card">
		<h2 style="color: rgba(255, 255, 255, 0.95); margin-bottom: 1rem;">⚔️ Chef Battle Arena</h2>
		
		<p style="color: var(--md-on-surface-variant); margin-bottom: 1.5rem;">
			Challenge two chefs to cook against each other! Select ingredients for each chef and watch them battle it out in an animated cooking showdown!
		</p>
		
		<button 
			class="chef-battle-launch-btn"
			on:click={() => showChefBattle = true}
		>
			⚔️ Launch Chef Battle Arena
		</button>
	</div>

	<!-- Backend API Test (kept for debugging) -->
	<div class="card">
		<h2 style="color: rgba(255, 255, 255, 0.95); margin-bottom: 1rem;">🔧 Backend Status</h2>
		
		<div class="message">
			{#if loading}
				<div style="display: flex; align-items: center; gap: 0.5rem;">
					<div class="loading"></div>
					<span>Checking backend connection...</span>
				</div>
			{:else if message}
				<strong style="color: rgba(255, 255, 255, 0.95);">Backend Response:</strong>
				<div style="margin-top: 0.5rem; padding: 0.75rem; background: rgba(0, 0, 0, 0.2); border-radius: 8px; font-family: monospace;">
					{message}
				</div>
			{:else}
				No response from backend
			{/if}
		</div>
		
		<button class="button" on:click={fetchMessage}>
			🔄 Check Backend
		</button>
	</div>
</main>

<footer style="text-align: center; padding: 2rem; color: rgba(255, 255, 255, 0.7); margin-top: 2rem;">
	<p style="margin: 0;">
		🍳 Built with ❤️ using Svelte, Django, and AI Integration
	</p>
	<p style="margin-top: 0.5rem; font-size: 0.9rem; color: rgba(255, 255, 255, 0.5);">
		Running in Docker with modern web technologies
	</p>
</footer>

<!-- Emoji Picker Component -->
<EmojiPicker 
	bind:visible={showEmojiPicker} 
	onSelect={addCustomEmoji} 
/>

<!-- Custom Emoji Generator Component -->
<CustomEmojiGenerator 
	bind:visible={showCustomGenerator} 
	onEmojiGenerated={handleCustomEmojiGenerated} 
/>

<!-- Chef Battle Component -->
<ChefBattle 
	bind:visible={showChefBattle} 
/>

<!-- Recipe Info Modal -->
{#if showRecipeInfo && selectedRecipe}
	<div class="recipe-info-overlay" role="dialog" aria-modal="true" aria-labelledby="recipe-title" tabindex="-1" on:click={closeRecipeInfo} on:keydown={(e) => { if (e.key === 'Escape') closeRecipeInfo(); }} style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0, 0, 0, 0.8); display: flex; align-items: center; justify-content: center; z-index: 1000; backdrop-filter: blur(4px);">
		<div class="recipe-info-modal" on:click|stopPropagation role="document" tabindex="-1" style="background: var(--md-surface, #1a1a1a); border: 2px solid rgb(16, 185, 129); border-radius: 12px; max-width: 600px; max-height: 80vh; width: 90%; overflow-y: auto; box-shadow: 0 0 30px rgba(16, 185, 129, 0.3);">
			<div class="recipe-info-header" style="display: flex; justify-content: space-between; align-items: center; padding: 1.5rem; border-bottom: 1px solid rgba(16, 185, 129, 0.3); background: rgba(16, 185, 129, 0.05); border-radius: 12px 12px 0 0;">
				<h2 id="recipe-title" style="color: rgb(16, 185, 129); margin: 0; font-size: 1.5rem;">🍳 Recipe Details</h2>
				<button class="close-btn" on:click={closeRecipeInfo} style="background: transparent; border: none; color: rgba(255, 255, 255, 0.7); cursor: pointer; font-size: 1.5rem; padding: 0.25rem; border-radius: 4px; transition: all 0.2s ease;">✕</button>
			</div>
			
			<div class="recipe-info-content" style="padding: 1.5rem;">
				<div class="recipe-title" style="margin-bottom: 1.5rem; text-align: center;">
					<h3 style="color: rgb(34, 211, 238); margin: 0 0 0.5rem 0; font-size: 1.3rem;">{selectedRecipe.name}</h3>
					<div class="recipe-meta" style="display: flex; justify-content: center; gap: 1rem; font-size: 0.9rem;">
						<span class="time" style="background: rgba(16, 185, 129, 0.1); padding: 0.25rem 0.75rem; border-radius: 20px; border: 1px solid rgba(16, 185, 129, 0.3);">⏱️ {selectedRecipe.preparation.total_time}</span>
						<span class="difficulty" style="background: rgba(16, 185, 129, 0.1); padding: 0.25rem 0.75rem; border-radius: 20px; border: 1px solid rgba(16, 185, 129, 0.3);">🎯 {selectedRecipe.preparation.difficulty}</span>
					</div>
				</div>
				
				<div class="recipe-section" style="margin-bottom: 1.5rem;">
					<h4 style="color: rgb(16, 185, 129); margin: 0 0 1rem 0; font-size: 1.1rem;">🥬 Ingredients:</h4>
					<div class="ingredients-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 0.75rem;">
						{#each selectedRecipe.ingredients as ingredient}
							<div class="ingredient-item" style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; background: rgba(255, 255, 255, 0.05); border-radius: 6px; border: 1px solid rgba(255, 255, 255, 0.1);">
								<span class="ingredient-emoji" style="font-size: 1.2rem;">{getIngredientEmoji(ingredient)}</span>
								<span class="ingredient-name" style="color: rgba(255, 255, 255, 0.9); font-weight: 500; flex: 1;">{ingredient}</span>
								{#if selectedRecipe.quantities[ingredient]}
									<span class="ingredient-quantity" style="color: rgb(236, 72, 153); font-size: 0.85rem; font-style: italic;">{selectedRecipe.quantities[ingredient]}</span>
								{/if}
							</div>
						{/each}
					</div>
				</div>
				
				<div class="recipe-section" style="margin-bottom: 1.5rem;">
					<h4 style="color: rgb(16, 185, 129); margin: 0 0 1rem 0; font-size: 1.1rem;">👨‍🍳 Preparation Steps:</h4>
					<div class="steps-list" style="display: flex; flex-direction: column; gap: 0.75rem;">
						{#each selectedRecipe.preparation.steps as step, index}
							<div class="step-item" style="display: flex; align-items: flex-start; gap: 1rem; padding: 0.75rem; background: rgba(255, 255, 255, 0.05); border-radius: 6px; border: 1px solid rgba(255, 255, 255, 0.1);">
								<span class="step-number" style="background: rgb(16, 185, 129); color: var(--md-surface, #1a1a1a); width: 24px; height: 24px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 0.8rem; flex-shrink: 0;">{index + 1}</span>
								<span class="step-text" style="color: rgba(255, 255, 255, 0.9); line-height: 1.4;">{step}</span>
							</div>
						{/each}
					</div>
				</div>
			</div>
			
			<div class="recipe-info-actions" style="padding: 1rem 1.5rem; border-top: 1px solid rgba(16, 185, 129, 0.3); background: rgba(16, 185, 129, 0.05); border-radius: 0 0 12px 12px; text-align: center;">
				<button class="close-recipe-btn" on:click={closeRecipeInfo} style="background: rgb(16, 185, 129); color: var(--md-surface, #1a1a1a); border: none; padding: 0.75rem 2rem; border-radius: 6px; cursor: pointer; font-weight: bold; transition: all 0.2s ease;">Close</button>
			</div>
		</div>
	</div>
{/if}

<style>
	.recipe-info-btn:hover {
		background: rgba(16, 185, 129, 0.1) !important;
		transform: scale(1.1);
	}
	
	.close-recipe-btn:hover {
		background: rgb(34, 211, 238) !important;
		transform: translateY(-1px);
	}
</style>
