<script>
	export let visible = false;
	
	// Import recipe API utilities for detailed recipe information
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
	
	let battleStarted = false;
	let battleFinished = false;
	/** @type {string|null} */
	let winner = null;
	/** @type {string[]} */
	let leftChefIngredients = [];
	/** @type {string[]} */
	let rightChefIngredients = [];
	
	// Recipe info modal state
	let showRecipeInfo = false;
	/** @type {Recipe|null} */
	let selectedRecipe = null;
	/** @type {string[]} */
	let selectedRecipeIngredients = [];
	
	// Street Fighter Style Battle System
	let leftChefHealth = 100;
	let rightChefHealth = 100;
	let maxHealth = 100;
	let battlePhase = 'setup'; // 'setup', 'fighting', 'finished'
	let currentRound = 1;
	let maxRounds = 3;
	let battleSpeed = 2000; // milliseconds between attacks (slowed down)
	let autoScrollEnabled = true;
	let scrollPosition = 0;
	let battleArena = null;
	
	// Attack animations
	let leftChefAttacking = false;
	let rightChefAttacking = false;
	let lastAttackType = { left: '', right: '' };
	let damageNumbers = [];
	let comboCount = { left: 0, right: 0 };
	let specialMoveReady = { left: false, right: false };
	let battleLogElement;
	let availableIngredients = [
		'tomato', 'chicken', 'rice', 'pasta', 'cheese', 'eggs', 'flour', 'butter',
		'onion', 'garlic', 'pepper', 'mushroom', 'spinach', 'potato', 'carrot',
		'beef', 'fish', 'lemon', 'herbs', 'cream', 'wine', 'bread', 'olive oil',
		'bacon', 'sausage', 'shrimp', 'salmon', 'tuna', 'pork', 'lamb', 'duck',
		'tofu', 'beans', 'lentils', 'chickpeas', 'quinoa', 'couscous', 'barley',
		'broccoli', 'cauliflower', 'zucchini', 'eggplant', 'bell pepper', 'celery',
		'cucumber', 'lettuce', 'cabbage', 'kale', 'arugula', 'swiss chard',
		'avocado', 'coconut', 'mango', 'pineapple', 'banana', 'apple', 'orange',
		'strawberry', 'blueberry', 'raspberry', 'blackberry', 'kiwi', 'grape',
		'chocolate', 'vanilla', 'cinnamon', 'nutmeg', 'paprika', 'cumin', 'coriander',
		'basil', 'oregano', 'thyme', 'rosemary', 'sage', 'parsley', 'dill',
		'ginger', 'turmeric', 'cardamom', 'clove', 'allspice', 'bay leaf',
		'yeast', 'baking powder', 'baking soda', 'sugar', 'honey', 'maple syrup',
		'peanut butter', 'jam', 'marmalade', 'caramel', 'butterscotch', 'fudge',
		'coffee', 'tea', 'cocoa', 'matcha', 'chai', 'espresso', 'latte',
		'soy sauce', 'teriyaki', 'sriracha', 'wasabi', 'salsa', 'guacamole',
		'hummus', 'tahini', 'pesto', 'marinara', 'alfredo', 'ragu'
	];
	let customIngredient = '';
	let showCustomInput = false;
	let showMoreIngredients = false;
	const INGREDIENTS_LIMIT = 10;
	let leftChefName = 'Chef Mario';
	let rightChefName = 'Chef Luigi';
	let leftRecipe = '';
	let rightRecipe = '';
	let battleLog = [];
	let animationFrame = 0;
	let battleAnimation = null;
	
	// Voting system variables
	let votingEnabled = false;
	let votingFinished = false;
	let leftVotes = 0;
	let rightVotes = 0;
	let hasVoted = false;
	let userVote = null;
	let votingTimeLeft = 15;
	let votingTimer = null;
	let totalVotes = 0;
	
	// API URL for recipe generation
	const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
	
	function toggleIngredientForChef(chef, ingredient) {
		if (chef === 'left') {
			if (leftChefIngredients.includes(ingredient)) {
				// Remove ingredient if already selected
				/** @type {string[]} */
				leftChefIngredients = leftChefIngredients.filter(i => i !== ingredient);
			} else {
				// Add ingredient if not selected
				/** @type {string[]} */
				leftChefIngredients = [...leftChefIngredients, ingredient];
			}
		} else {
			if (rightChefIngredients.includes(ingredient)) {
				// Remove ingredient if already selected
				/** @type {string[]} */
				rightChefIngredients = rightChefIngredients.filter(i => i !== ingredient);
			} else {
				// Add ingredient if not selected
				/** @type {string[]} */
				rightChefIngredients = [...rightChefIngredients, ingredient];
			}
		}
	}
	
	function addCustomIngredient(chef) {
		if (customIngredient.trim()) {
			const ingredient = customIngredient.trim().toLowerCase();
			// Add to available ingredients if not already there
			if (!availableIngredients.includes(ingredient)) {
				availableIngredients = [...availableIngredients, ingredient];
			}
			// Toggle ingredient for chef (will add since it's new)
			toggleIngredientForChef(chef, ingredient);
			customIngredient = '';
		}
	}
	
	function toggleCustomInput() {
		showCustomInput = !showCustomInput;
		customIngredient = '';
	}
	
	function removeIngredientFromChef(chef, ingredient) {
		if (chef === 'left') {
			leftChefIngredients = leftChefIngredients.filter(i => i !== ingredient);
		} else {
			rightChefIngredients = rightChefIngredients.filter(i => i !== ingredient);
		}
	}
	
	async function generateRecipe(chef, ingredients) {
		if (ingredients.length === 0) return '';
		
		try {
			const response = await fetch(`${API_URL}/api/fridge-query/`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({ ingredients: ingredients.join(', ') })
			});
			
			const data = await response.json();
			if (data.success && data.suggestions.length > 0) {
				return data.suggestions[0];
			}
		} catch (error) {
			console.error('Recipe generation error:', error);
		}
		
		// Enhanced fallback recipe based on ingredients
		const mainIngredient = ingredients[0];
		const dishTypes = ['Stir-Fry', 'Pasta', 'Salad', 'Soup', 'Curry', 'Tacos', 'Pizza', 'Bowl'];
		const cookingStyles = ['Spicy', 'Herb-Crusted', 'Garlic', 'Lemon', 'Sesame', 'Honey-Glazed'];
		
		const dishType = dishTypes[Math.floor(Math.random() * dishTypes.length)];
		const cookingStyle = cookingStyles[Math.floor(Math.random() * cookingStyles.length)];
		
		if (ingredients.length === 1) {
			return `${cookingStyle} ${mainIngredient} ${dishType}`;
		} else if (ingredients.length === 2) {
			return `${cookingStyle} ${ingredients[0]} & ${ingredients[1]} ${dishType}`;
		} else {
			return `${cookingStyle} Mixed ${dishType} with ${ingredients.slice(0, 3).join(', ')}`;
		}
	}
	
	async function startBattle() {
		if (leftChefIngredients.length === 0 || rightChefIngredients.length === 0) {
			alert('Both chefs need at least one ingredient!');
			return;
		}
		
		// Initialize battle state
		battlePhase = 'fighting';
		battleStarted = true;
		battleFinished = false;
		winner = null;
		leftChefHealth = maxHealth;
		rightChefHealth = maxHealth;
		currentRound = 1;
		battleLog = [];
		damageNumbers = [];
		comboCount = { left: 0, right: 0 };
		specialMoveReady = { left: false, right: false };
		
		// Show recipe generation in progress
		battleLog.push(`📝 Generating recipes from ingredients...`);
		battleLog.push(`🥬 Left Chef: ${leftChefIngredients.join(', ')}`);
		battleLog.push(`🥬 Right Chef: ${rightChefIngredients.join(', ')}`);
		
		// Generate recipes for both chefs
		leftRecipe = await generateRecipe('left', leftChefIngredients);
		rightRecipe = await generateRecipe('right', rightChefIngredients);
		
		// Show generated recipes
		battleLog.push(`🍳 Left Chef creates: ${leftRecipe}`);
		battleLog.push(`🍳 Right Chef creates: ${rightRecipe}`);
		
		// Start Street Fighter style battle
		startStreetFighterBattle();
	}
	
	function startStreetFighterBattle() {
		battleLog.push(`🥊 ROUND ${currentRound} - FIGHT!`);
		
		// Start the battle loop
		battleAnimation = setInterval(() => {
			executeBattleTurn();
		}, battleSpeed);
	}
	
	function executeBattleTurn() {
		if (battlePhase !== 'fighting') return;
		
		// Random attack pattern
		const attackChance = Math.random();
		
		if (attackChance < 0.4) {
			// Left chef attacks
			executeAttack('left');
		} else if (attackChance < 0.8) {
			// Right chef attacks
			executeAttack('right');
		} else {
			// Both attack simultaneously
			executeAttack('left');
			setTimeout(() => executeAttack('right'), 1000);
		}
		
		// Check for battle end
		checkBattleEnd();
		
		// Auto-scroll battle log
		if (autoScrollEnabled) {
			autoScrollBattle();
		}
	}
	
	function executeAttack(attacker) {
		const defender = attacker === 'left' ? 'right' : 'left';
		const attackerName = attacker === 'left' ? leftChefName : rightChefName;
		const defenderName = defender === 'left' ? leftChefName : rightChefName;
		
		// Calculate damage based on ingredients
		const ingredients = attacker === 'left' ? leftChefIngredients : rightChefIngredients;
		const damage = calculateDamage(ingredients);
		
		// Apply damage
		if (defender === 'right') {
			rightChefHealth = Math.max(0, rightChefHealth - damage);
		} else {
			leftChefHealth = Math.max(0, leftChefHealth - damage);
		}
		
		// Update attack animation
		if (attacker === 'left') {
			leftChefAttacking = true;
			setTimeout(() => leftChefAttacking = false, 800);
		} else {
			rightChefAttacking = true;
			setTimeout(() => rightChefAttacking = false, 800);
		}
		
		// Add damage number
		addDamageNumber(attacker, damage);
		
		// Update combo
		comboCount[attacker]++;
		if (comboCount[attacker] >= 3) {
			specialMoveReady[attacker] = true;
		}
		
		// Log the attack
		const attackType = getAttackType(ingredients);
		lastAttackType[attacker] = attackType;
		battleLog.push(`👊 ${attackerName} uses ${attackType} for ${damage} damage!`);
		
		// Special move check
		if (specialMoveReady[attacker] && Math.random() < 0.3) {
			executeSpecialMove(attacker);
		}
	}
	
	function calculateDamage(ingredients) {
		// Base damage plus ingredient bonus
		let baseDamage = 5 + Math.floor(Math.random() * 10);
		let ingredientBonus = ingredients.length * 2;
		
		// Special ingredient bonuses
		const specialIngredients = ['truffle', 'saffron', 'caviar', 'foie gras', 'wagyu'];
		const hasSpecial = ingredients.some(ing => 
			specialIngredients.some(special => ing.toLowerCase().includes(special.toLowerCase()))
		);
		
		if (hasSpecial) {
			ingredientBonus += 10;
		}
		
		return baseDamage + ingredientBonus;
	}
	
	function getAttackType(ingredients) {
		const attacks = [
			'Knife Strike', 'Pan Attack', 'Fire Blast', 'Spice Storm', 
			'Ultimate Chop', 'Searing Strike', 'Flaming Throw', 'Sauce Splash'
		];
		
		// Ingredient-based attack names
		if (ingredients.some(i => i.includes('fire') || i.includes('spice'))) {
			return '🔥 Flaming Fury';
		} else if (ingredients.some(i => i.includes('knife') || i.includes('sharp'))) {
			return '⚡ Lightning Blade';
		} else if (ingredients.some(i => i.includes('sweet') || i.includes('sugar'))) {
			return '🍯 Sweet Revenge';
		}
		
		return attacks[Math.floor(Math.random() * attacks.length)];
	}
	
	function executeSpecialMove(attacker) {
		const attackerName = attacker === 'left' ? leftChefName : rightChefName;
		const defender = attacker === 'left' ? 'right' : 'left';
		const specialDamage = 25;
		
		// Apply massive damage
		if (defender === 'right') {
			rightChefHealth = Math.max(0, rightChefHealth - specialDamage);
		} else {
			leftChefHealth = Math.max(0, leftChefHealth - specialDamage);
		}
		
		// Reset combo
		comboCount[attacker] = 0;
		specialMoveReady[attacker] = false;
		
		// Add dramatic damage number
		addDamageNumber(attacker, specialDamage, true);
		
		battleLog.push(`💥 ${attackerName} unleashes ULTIMATE CULINARY STRIKE for ${specialDamage} damage!`);
	}
	
	function addDamageNumber(attacker, damage, isSpecial = false) {
		const id = Date.now() + Math.random();
		const side = attacker === 'left' ? 'right' : 'left';
		
		damageNumbers.push({
			id,
			damage,
			side,
			isSpecial,
			y: 50,
			opacity: 1
		});
		
		// Remove damage number after animation
		setTimeout(() => {
			damageNumbers = damageNumbers.filter(d => d.id !== id);
		}, 2000);
	}
	
	function checkBattleEnd() {
		if (leftChefHealth <= 0 || rightChefHealth <= 0) {
			endBattle();
		}
	}
	
	function endBattle() {
		battlePhase = 'finished';
		battleFinished = true;
		
		if (battleAnimation) {
			clearInterval(battleAnimation);
			battleAnimation = null;
		}
		
		// Determine winner
		if (leftChefHealth > rightChefHealth) {
			winner = 'left';
			battleLog.push(`🏆 ${leftChefName} WINS THE BATTLE!`);
		} else if (rightChefHealth > leftChefHealth) {
			winner = 'right';
			battleLog.push(`🏆 ${rightChefName} WINS THE BATTLE!`);
		} else {
			winner = 'draw';
			battleLog.push(`🤝 IT'S A DRAW!`);
		}
		
		// Enable voting after battle
		setTimeout(() => {
			votingEnabled = true;
			startVoting();
		}, 2000);
	}
	
	function autoScrollBattle() {
		// Smooth scroll to bottom of battle log
		const battleLogElement = document.querySelector('.battle-log');
		if (battleLogElement) {
			battleLogElement.scrollTop = battleLogElement.scrollHeight;
		}
	}
	
	function resetBattle() {
		// Reset all battle state
		battlePhase = 'setup';
		battleStarted = false;
		battleFinished = false;
		winner = null;
		leftChefHealth = maxHealth;
		rightChefHealth = maxHealth;
		currentRound = 1;
		battleLog = [];
		damageNumbers = [];
		comboCount = { left: 0, right: 0 };
		specialMoveReady = { left: false, right: false };
		
		// Reset ingredients and recipes
		leftChefIngredients = [];
		rightChefIngredients = [];
		leftRecipe = '';
		rightRecipe = '';
		animationFrame = 0;
		
		// Reset voting variables
		votingEnabled = false;
		votingFinished = false;
		leftVotes = 0;
		rightVotes = 0;
		hasVoted = false;
		userVote = null;
		votingTimeLeft = 15;
		totalVotes = 0;
		
		if (battleAnimation) {
			clearInterval(battleAnimation);
			battleAnimation = null;
		}
		
		if (votingTimer) {
			clearInterval(votingTimer);
			votingTimer = null;
		}
	}
	
	function startVoting() {
		votingEnabled = true;
		votingFinished = false;
		votingTimeLeft = 15;
		hasVoted = false;
		userVote = null;
		
		// Add some simulated votes to make it interesting
		simulateVoting();
		
		// Start voting timer
		votingTimer = setInterval(() => {
			votingTimeLeft--;
			if (votingTimeLeft <= 0) {
				finishVoting();
			}
		}, 1000);
		
		battleLog = [...battleLog, '🗳️ VOTING IS NOW OPEN! Choose your winner!'];
	}
	
	function simulateVoting() {
		// Simulate some initial votes to make it interesting
		const simulatedVotes = Math.floor(Math.random() * 10) + 5;
		for (let i = 0; i < simulatedVotes; i++) {
			setTimeout(() => {
				if (votingEnabled && !votingFinished) {
					if (Math.random() > 0.5) {
						leftVotes++;
					} else {
						rightVotes++;
					}
					totalVotes = leftVotes + rightVotes;
				}
			}, Math.random() * 8000);
		}
	}
	
	function voteForChef(chef) {
		if (!votingEnabled || votingFinished || hasVoted) return;
		
		hasVoted = true;
		userVote = chef;
		
		if (chef === 'left') {
			leftVotes++;
		} else {
			rightVotes++;
		}
		
		totalVotes = leftVotes + rightVotes;
		battleLog = [...battleLog, `🗳️ You voted for ${chef === 'left' ? leftChefName : rightChefName}!`];
	}
	
	function finishVoting() {
		if (votingTimer) {
			clearInterval(votingTimer);
			votingTimer = null;
		}
		
		votingEnabled = false;
		votingFinished = true;
		
		// Determine winner based on votes
		const voteWinner = leftVotes > rightVotes ? 'left' : 'right';
		const voteWinnerName = voteWinner === 'left' ? leftChefName : rightChefName;
		const voteWinnerRecipe = voteWinner === 'left' ? leftRecipe : rightRecipe;
		
		// Update winner based on voting results
		winner = voteWinner;
		
		battleLog = [...battleLog, `🏆 THE PEOPLE HAVE SPOKEN! ${voteWinnerName} wins with ${leftVotes + rightVotes} total votes!`];
		battleLog = [...battleLog, `📊 Final Score: ${leftChefName}: ${leftVotes} vs ${rightChefName}: ${rightVotes}`];
		battleLog = [...battleLog, `🍳 Winning Recipe: ${voteWinnerRecipe}`];
		battleLog = [...battleLog, '🎉 Democracy tastes delicious!'];
	}
	
	function closeModal() {
		visible = false;
		resetBattle();
	}
	
	async function openRecipeInfo(/** @type {string} */ recipeName, /** @type {string[]} */ ingredients) {
		try {
			console.log('ChefBattle: Opening recipe info for:', recipeName, 'with ingredients:', ingredients);
			
			// Extract just the recipe name from the AI suggestion format
			// AI suggestions are like "🍗 Chicken Stir-Fry: Cut chicken into bite-sized pieces."
			// We need just "🍗 Chicken Stir-Fry" for the API
			const cleanRecipeName = recipeName.split(':')[0].trim();
			
			console.log('ChefBattle: Clean recipe name for API:', cleanRecipeName);
			
			// Fetch recipe details from backend API
			const recipe = await getRecipeDetails(cleanRecipeName, ingredients);
			
			console.log('ChefBattle: Recipe details received:', recipe);
			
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
</script>

{#if visible}
	<div class="chef-battle-overlay" role="dialog" aria-modal="true" aria-labelledby="battle-title" tabindex="-1" on:click={closeModal} on:keydown={(e) => { if (e.key === 'Escape') closeModal(); }}>
		<div class="chef-battle-arena" on:click|stopPropagation role="document" tabindex="-1">
			<div class="battle-header">
				<h2 id="battle-title">⚔️ Chef Battle Arena 🍳</h2>
				<button class="close-btn" on:click={closeModal}>✕</button>
			</div>
			
			<div class="battle-content">
				{#if !battleStarted}
					<!-- Setup Phase -->
					<div class="setup-phase">
						<div class="chef-setup left-chef">
							<h3>👨‍🍳 {leftChefName}</h3>
							<input type="text" bind:value={leftChefName} placeholder="Chef name" class="chef-name-input"/>
							<div class="ingredients-section">
								<h4>Select Ingredients:</h4>
								<div class="available-ingredients">
									{#each availableIngredients.slice(0, showMoreIngredients ? availableIngredients.length : INGREDIENTS_LIMIT) as ingredient}
										<button class="ingredient-btn" class:selected={leftChefIngredients.includes(ingredient)} on:click={() => toggleIngredientForChef('left', ingredient)}>
											{getIngredientEmoji(ingredient)} {ingredient}
										</button>
									{/each}
								</div>
								{#if availableIngredients.length > INGREDIENTS_LIMIT}
									<button class="show-more-btn" on:click={() => showMoreIngredients = !showMoreIngredients}>
										{showMoreIngredients ? '📖 Show Less' : '📚 Show More'} ({availableIngredients.length - INGREDIENTS_LIMIT} more)
									</button>
								{/if}
								<div class="custom-ingredient-section">
									<button class="add-custom-btn" on:click={toggleCustomInput}>➕ Add Custom Ingredient</button>
									{#if showCustomInput}
										<div class="custom-input-group">
											<input type="text" bind:value={customIngredient} placeholder="Enter any ingredient..." class="custom-ingredient-input" on:keydown={(e) => { if (e.key === 'Enter') { addCustomIngredient('left'); } }}/>
											<button class="add-ingredient-btn" on:click={() => addCustomIngredient('left')} disabled={!customIngredient.trim()}>Add to Chef</button>
											<button class="cancel-btn" on:click={toggleCustomInput}>Cancel</button>
										</div>
									{/if}
								</div>
								<div class="selected-ingredients">
									{#each leftChefIngredients as ingredient}
										<span class="selected-ingredient">
											{getIngredientEmoji(ingredient)} {ingredient}
											<button on:click={() => removeIngredientFromChef('left', ingredient)}>✕</button>
										</span>
									{/each}
								</div>
							</div>
						</div>
						
						<div class="vs-divider">
							<div class="vs-text">VS</div>
						</div>
						
						<div class="chef-setup right-chef">
							<h3>👨‍🍳 {rightChefName}</h3>
							<input type="text" bind:value={rightChefName} placeholder="Chef name" class="chef-name-input"/>
							<div class="ingredients-section">
								<h4>Select Ingredients:</h4>
								<div class="available-ingredients">
									{#each availableIngredients.slice(0, showMoreIngredients ? availableIngredients.length : INGREDIENTS_LIMIT) as ingredient}
										<button class="ingredient-btn" class:selected={rightChefIngredients.includes(ingredient)} on:click={() => toggleIngredientForChef('right', ingredient)}>
											{getIngredientEmoji(ingredient)} {ingredient}
										</button>
									{/each}
								</div>
								{#if availableIngredients.length > INGREDIENTS_LIMIT}
									<button class="show-more-btn" on:click={() => showMoreIngredients = !showMoreIngredients}>
										{showMoreIngredients ? '📖 Show Less' : '📚 Show More'} ({availableIngredients.length - INGREDIENTS_LIMIT} more)
									</button>
								{/if}
								<div class="custom-ingredient-section">
									<button class="add-custom-btn" on:click={toggleCustomInput}>➕ Add Custom Ingredient</button>
									{#if showCustomInput}
										<div class="custom-input-group">
											<input type="text" bind:value={customIngredient} placeholder="Enter any ingredient..." class="custom-ingredient-input" on:keydown={(e) => { if (e.key === 'Enter') { addCustomIngredient('right'); } }}/>
											<button class="add-ingredient-btn" on:click={() => addCustomIngredient('right')} disabled={!customIngredient.trim()}>Add to Chef</button>
											<button class="cancel-btn" on:click={toggleCustomInput}>Cancel</button>
										</div>
									{/if}
								</div>
								<div class="selected-ingredients">
									{#each rightChefIngredients as ingredient}
										<span class="selected-ingredient">
											{getIngredientEmoji(ingredient)} {ingredient}
											<button on:click={() => removeIngredientFromChef('right', ingredient)}>✕</button>
										</span>
									{/each}
								</div>
							</div>
						</div>
					</div>
					
					<div class="battle-controls">
						<button class="start-battle-btn" on:click={startBattle} disabled={leftChefIngredients.length === 0 || rightChefIngredients.length === 0}>
							⚔️ Start Battle!
						</button>
					</div>
					
				{:else if battleStarted && !battleFinished}
					<!-- Street Fighter Battle Phase -->
					<div class="street-fighter-battle">
						<div class="battle-hud">
							<div class="health-bar-container left-health">
								<div class="chef-info">
									<span class="chef-name-hud">{leftChefName}</span>
									<span class="health-text">{leftChefHealth}%</span>
								</div>
								<div class="health-bar-bg">
									<div class="health-bar left-health-bar" style="width: {leftChefHealth}%"></div>
								</div>
								{#if comboCount.left >= 3}
									<div class="special-ready">⚡ SPECIAL READY!</div>
								{/if}
							</div>
							
							<div class="battle-timer">
								<div class="vs-display">VS</div>
								<div class="round-display">ROUND {currentRound}</div>
							</div>
							
							<div class="health-bar-container right-health">
								<div class="chef-info">
									<span class="health-text">{rightChefHealth}%</span>
									<span class="chef-name-hud">{rightChefName}</span>
								</div>
								<div class="health-bar-bg">
									<div class="health-bar right-health-bar" style="width: {rightChefHealth}%"></div>
								</div>
								{#if comboCount.right >= 3}
									<div class="special-ready">⚡ SPECIAL READY!</div>
								{/if}
							</div>
						</div>
						
						<div class="battle-arena-street">
							<div class="fighter-sprite left-fighter {leftChefAttacking ? 'attacking' : ''}">
								<div class="chef-character">👨‍🍳</div>
								<div class="fighter-name">{leftChefName}</div>
								{#if leftChefAttacking}
									<div class="attack-text left-attack-text">{getAttackType(leftChefIngredients)}</div>
									<div class="attack-effect left-attack">
										<div class="damage-indicator">-{calculateDamage(leftChefIngredients)}</div>
									</div>
								{/if}
							</div>
							
							<div class="battle-center-effects">
								{#if leftChefAttacking && rightChefAttacking}
									<div class="collision-effect">💥</div>
								{:else if leftChefAttacking}
									<div class="left-attack-effect">🔥</div>
								{:else if rightChefAttacking}
									<div class="right-attack-effect">🔥</div>
								{/if}
							</div>
							
							<div class="fighter-sprite right-fighter {rightChefAttacking ? 'attacking' : ''}">
								<div class="chef-character">👨‍🍳</div>
								<div class="fighter-name">{rightChefName}</div>
								{#if rightChefAttacking}
									<div class="attack-text right-attack-text">{getAttackType(rightChefIngredients)}</div>
									<div class="attack-effect right-attack">
										<div class="damage-indicator">-{calculateDamage(rightChefIngredients)}</div>
									</div>
								{/if}
							</div>
						</div>
						
						{#each damageNumbers as damage}
							<div class="damage-number {damage.side} {damage.isSpecial ? 'special' : ''}" style="top: {damage.y}%; opacity: {damage.opacity}">
								{damage.isSpecial ? '💥' : '-'}{damage.damage}
							</div>
						{/each}
						
						<div class="battle-log-container">
							<div class="battle-log" bind:this={battleLogElement}>
								{#each battleLog as logEntry}
									<div class="log-entry">{logEntry}</div>
								{/each}
							</div>
						</div>
					</div>
				{/if}
				
				<!-- Voting Section - Outside battle blocks -->
				{#if votingEnabled}
					<div class="voting-section">
						<div class="voting-header">
							<h3>🗳️ VOTING IS OPEN! 🗳️</h3>
							<div class="voting-timer">
								<div class="timer-display">⏰ Time Left: {votingTimeLeft}s</div>
								<div class="vote-count">📊 Total Votes: {totalVotes}</div>
							</div>
						</div>
						
						<div class="voting-arena">
							<div class="chef-voting-card {userVote === 'left' ? 'voted' : ''} {winner === 'left' ? 'winner' : ''}">
								<div class="chef-info">
									<div class="chef-avatar">👨‍🍳</div>
									<h4>{leftChefName}</h4>
									<div class="recipe-info-container">
										<p class="recipe-preview">{leftRecipe}</p>
										{#if leftRecipe}
											<button class="recipe-info-btn" on:click={() => openRecipeInfo(leftRecipe, /** @type {string[]} */ (leftChefIngredients))} title="View recipe details">ℹ️</button>
										{/if}
									</div>
								</div>
								<div class="vote-section">
									<div class="vote-count-display">
										<span class="vote-number">{leftVotes}</span>
										<span class="vote-label">votes</span>
									</div>
									<button class="vote-btn {userVote === 'left' ? 'voted' : ''}" on:click={() => voteForChef('left')} disabled={hasVoted || !votingEnabled}>
										{#if userVote === 'left'}
											✅ VOTED
										{:else if hasVoted}
											❌ ALREADY VOTED
										{:else}
											🗳️ VOTE FOR THIS CHEF
										{/if}
									</button>
								</div>
							</div>
							
							<div class="vs-divider voting-vs">VS</div>
							
							<div class="chef-voting-card {userVote === 'right' ? 'voted' : ''} {winner === 'right' ? 'winner' : ''}">
								<div class="chef-info">
									<div class="chef-avatar">👨‍🍳</div>
									<h4>{rightChefName}</h4>
									<div class="recipe-info-container">
										<p class="recipe-preview">{rightRecipe}</p>
										{#if rightRecipe}
											<button class="recipe-info-btn" on:click={() => openRecipeInfo(rightRecipe, /** @type {string[]} */ (rightChefIngredients))} title="View recipe details">ℹ️</button>
										{/if}
									</div>
								</div>
								<div class="vote-section">
									<div class="vote-count-display">
										<span class="vote-number">{rightVotes}</span>
										<span class="vote-label">votes</span>
									</div>
									<button class="vote-btn {userVote === 'right' ? 'voted' : ''}" on:click={() => voteForChef('right')} disabled={hasVoted || !votingEnabled}>
										{#if userVote === 'right'}
											✅ VOTED
										{:else if hasVoted}
											❌ ALREADY VOTED
										{:else}
											🗳️ VOTE FOR THIS CHEF
										{/if}
									</button>
								</div>
							</div>
						</div>
						
						{#if hasVoted}
							<div class="voted-confirmation">
								<p>✅ You voted for {userVote === 'left' ? leftChefName : rightChefName}! Wait for voting to end...</p>
							</div>
						{/if}
					</div>
				{/if}
				
				<!-- Results Section -->
				{#if battleFinished}
					<div class="results-phase">
						{#if votingFinished}
							<div class="voting-results">
								<h2>🗳️ VOTING RESULTS 🏆</h2>
								<div class="final-vote-display">
									<div class="vote-result-card {winner === 'left' ? 'winner' : ''}">
										<div class="chef-avatar-large">👨‍🍳</div>
										<h3>{leftChefName}</h3>
										<div class="vote-stats">
											<div class="vote-number-large">{leftVotes}</div>
											<div class="vote-label-large">VOTES</div>
											<div class="vote-percentage">{totalVotes > 0 ? Math.round((leftVotes / totalVotes) * 100) : 0}%</div>
										</div>
										<div class="recipe-result-container">
											<div class="recipe-result">{leftRecipe}</div>
											{#if leftRecipe}
												<button class="recipe-info-btn" on:click={() => openRecipeInfo(leftRecipe, /** @type {string[]} */ (leftChefIngredients))} title="View recipe details">ℹ️</button>
											{/if}
										</div>
									</div>
									
									<div class="results-divider">
										<div class="winner-announcement-text">🏆 WINNER 🏆</div>
									</div>
									
									<div class="vote-result-card {winner === 'right' ? 'winner' : ''}">
										<div class="chef-avatar-large">👨‍🍳</div>
										<h3>{rightChefName}</h3>
										<div class="vote-stats">
											<div class="vote-number-large">{rightVotes}</div>
											<div class="vote-label-large">VOTES</div>
											<div class="vote-percentage">{totalVotes > 0 ? Math.round((rightVotes / totalVotes) * 100) : 0}%</div>
										</div>
										<div class="recipe-result-container">
											<div class="recipe-result">{rightRecipe}</div>
											{#if rightRecipe}
												<button class="recipe-info-btn" on:click={() => openRecipeInfo(rightRecipe, /** @type {string[]} */ (rightChefIngredients))} title="View recipe details">ℹ️</button>
											{/if}
										</div>
									</div>
								</div>
								
								<div class="democracy-message">
									<p>🎉 The people have spoken! Democracy tastes delicious!</p>
									<p>📊 Total votes cast: {totalVotes}</p>
								</div>
							</div>
						{:else}
							<div class="winner-announcement">
								<h2>🏆 Battle Complete! 🏆</h2>
								<div class="winner-display">
									{#if winner === 'left'}
										<div class="winner-chef">
											<div class="winner-trophy">🏆</div>
											<div class="chef-sprite-large">👨‍🍳</div>
											<h3>{leftChefName}</h3>
											<div class="winning-recipe-container">
												<p class="winning-recipe">{leftRecipe}</p>
												{#if leftRecipe}
													<button class="recipe-info-btn" on:click={() => openRecipeInfo(leftRecipe, /** @type {string[]} */ (leftChefIngredients))} title="View recipe details">ℹ️</button>
												{/if}
											</div>
										</div>
									{:else}
										<div class="winner-chef">
											<div class="winner-trophy">🏆</div>
											<div class="chef-sprite-large">👨‍🍳</div>
											<h3>{rightChefName}</h3>
											<div class="winning-recipe-container">
												<p class="winning-recipe">{rightRecipe}</p>
												{#if rightRecipe}
													<button class="recipe-info-btn" on:click={() => openRecipeInfo(rightRecipe, /** @type {string[]} */ (rightChefIngredients))} title="View recipe details">ℹ️</button>
												{/if}
											</div>
										</div>
									{/if}
								</div>
							</div>
						{/if}
						
						<div class="results-actions">
							<button class="new-battle-btn" on:click={resetBattle}>🔄 New Battle</button>
							<button class="close-battle-btn" on:click={closeModal}>🎉 Close Arena</button>
						</div>
						
						<div class="final-battle-log">
							<h4>📜 Complete Battle Log:</h4>
							<div class="log-entries">
								{#each battleLog as log}
									<div class="log-entry">{log}</div>
								{/each}
							</div>
						</div>
					</div>
				{/if}
			</div>
		</div>
	</div>
	
	<!-- Recipe Info Modal -->
	{#if showRecipeInfo && selectedRecipe}
		<div class="recipe-info-overlay" role="dialog" aria-modal="true" aria-labelledby="recipe-title" tabindex="-1" on:click={closeRecipeInfo} on:keydown={(e) => { if (e.key === 'Escape') closeRecipeInfo(); }}>
			<div class="recipe-info-modal" on:click|stopPropagation role="document" tabindex="-1">
				<div class="recipe-info-header">
					<h2 id="recipe-title">🍳 Recipe Details</h2>
					<button class="close-btn" on:click={closeRecipeInfo}>✕</button>
				</div>
				
				<div class="recipe-info-content">
					<div class="recipe-title">
						<h3>{selectedRecipe.name}</h3>
						<div class="recipe-meta">
							<span class="time">⏱️ {selectedRecipe.preparation.total_time}</span>
							<span class="difficulty">🎯 {selectedRecipe.preparation.difficulty}</span>
						</div>
					</div>
					
					<div class="recipe-section">
						<h4>🥬 Ingredients:</h4>
						<div class="ingredients-grid">
							{#each selectedRecipe.ingredients as ingredient}
								<div class="ingredient-item">
									<span class="ingredient-emoji">{getIngredientEmoji(ingredient)}</span>
									<span class="ingredient-name">{ingredient}</span>
									{#if selectedRecipe.quantities[ingredient]}
										<span class="ingredient-quantity">{selectedRecipe.quantities[ingredient]}</span>
									{/if}
								</div>
							{/each}
						</div>
					</div>
					
					<div class="recipe-section">
						<h4>👨‍🍳 Preparation Steps:</h4>
						<div class="steps-list">
							{#each selectedRecipe.preparation.steps as step, index}
								<div class="step-item">
									<span class="step-number">{index + 1}</span>
									<span class="step-text">{step}</span>
								</div>
							{/each}
						</div>
					</div>
				</div>
				
				<div class="recipe-info-actions">
					<button class="close-recipe-btn" on:click={closeRecipeInfo}>Close</button>
				</div>
			</div>
		</div>
	{/if}
{/if}

<style>
	.chef-battle-overlay {
		position: fixed;
		top: 0;
		left: 0;
		right: 0;
		bottom: 0;
		background: rgba(0, 0, 0, 0.9);
		display: flex;
		align-items: center;
		justify-content: center;
		z-index: 1000;
		backdrop-filter: blur(8px);
	}
	
	.chef-battle-arena {
		background: var(--md-surface);
		border: 2px solid rgba(255, 0, 128, 0.3);
		border-radius: 20px;
		max-width: 95vw;
		max-height: 95vh;
		width: 1200px;
		height: 800px;
		box-shadow: 0 0 50px rgba(255, 0, 128, 0.3);
		overflow: hidden;
		position: relative;
	}
	
	.chef-battle-arena::before {
		content: '';
		position: absolute;
		top: 0;
		left: 0;
		right: 0;
		height: 3px;
		background: linear-gradient(90deg, var(--cyber-green), var(--cyber-pink), var(--cyber-cyan));
		animation: scan-line 3s linear infinite;
	}
	
	.battle-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1.5rem;
		background: rgba(255, 0, 128, 0.1);
		border-bottom: 1px solid rgba(255, 0, 128, 0.3);
	}
	
	.battle-header h2 {
		margin: 0;
		color: var(--cyber-pink);
		font-size: 1.8rem;
		font-weight: 600;
		text-shadow: 0 0 10px rgba(255, 0, 128, 0.5);
	}
	
	.close-btn {
		background: none;
		border: none;
		color: var(--md-on-surface-variant);
		font-size: 1.5rem;
		cursor: pointer;
		padding: 0.5rem;
		border-radius: 50%;
		transition: all 0.2s ease;
	}
	
	.close-btn:hover {
		background: rgba(255, 0, 128, 0.2);
		color: var(--cyber-pink);
	}
	
	.battle-content {
		padding: 1.5rem;
		height: calc(100% - 100px);
		overflow-y: auto;
	}
	
	/* Setup Phase Styles */
	.setup-phase {
		display: grid;
		grid-template-columns: 1fr auto 1fr;
		gap: 2rem;
		height: 100%;
	}
	
	.chef-setup {
		background: var(--md-surface-variant);
		border-radius: 12px;
		padding: 1.5rem;
		border: 1px solid rgba(255, 255, 255, 0.1);
	}
	
	.chef-setup h3 {
		color: var(--md-on-surface);
		margin-bottom: 1rem;
		text-align: center;
	}
	
	.chef-name-input {
		width: 100%;
		padding: 0.5rem;
		background: var(--md-surface);
		border: 1px solid rgba(255, 255, 255, 0.2);
		border-radius: 6px;
		color: var(--md-on-surface);
		margin-bottom: 1.5rem;
		text-align: center;
		font-weight: 600;
	}
	
	.ingredients-section h4 {
		color: var(--cyber-green);
		margin-bottom: 1rem;
	}
	
	.available-ingredients {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
		gap: 0.5rem;
		margin-bottom: 1rem;
	}
	
	.ingredient-btn {
		padding: 0.5rem;
		background: var(--md-surface);
		border: 1px solid rgba(255, 255, 255, 0.2);
		border-radius: 6px;
		color: var(--md-on-surface);
		cursor: pointer;
		transition: all 0.2s ease;
		font-size: 0.85rem;
	}
	
	.ingredient-btn:hover {
		border-color: var(--cyber-green);
		color: var(--cyber-green);
		transform: translateY(-1px);
	}
	
	.ingredient-btn.selected {
		background: rgba(0, 255, 65, 0.2);
		border-color: var(--cyber-green);
		color: var(--cyber-green);
	}
	
	.show-more-btn {
		width: 100%;
		padding: 0.75rem;
		background: rgba(255, 0, 128, 0.1);
		border: 1px solid rgba(255, 0, 128, 0.3);
		border-radius: 6px;
		color: var(--cyber-pink);
		cursor: pointer;
		transition: all 0.2s ease;
		font-size: 0.9rem;
		font-weight: 600;
		margin-top: 0.5rem;
	}
	
	.show-more-btn:hover {
		background: rgba(255, 0, 128, 0.2);
		border-color: var(--cyber-pink);
		transform: translateY(-1px);
	}
	
	.selected-ingredients {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	
	.selected-ingredient {
		display: flex;
		align-items: center;
		gap: 0.25rem;
		padding: 0.25rem 0.5rem;
		background: rgba(0, 255, 65, 0.1);
		border: 1px solid var(--cyber-green);
		border-radius: 20px;
		color: var(--cyber-green);
		font-size: 0.85rem;
	}
	
	.selected-ingredient button {
		background: none;
		border: none;
		color: var(--cyber-green);
		cursor: pointer;
		padding: 0;
		font-size: 0.8rem;
	}
	
	.vs-divider {
		display: flex;
		align-items: center;
		justify-content: center;
	}
	
	.vs-text {
		font-size: 2rem;
		font-weight: bold;
		color: var(--cyber-pink);
		text-shadow: 0 0 20px rgba(255, 0, 128, 0.8);
		animation: pulse 2s infinite;
	}
	
	@keyframes pulse {
		0%, 100% { transform: scale(1); }
		50% { transform: scale(1.1); }
	}
	
	.battle-controls {
		grid-column: 1 / -1;
		text-align: center;
		margin-top: 2rem;
	}
	
	.start-battle-btn {
		padding: 1rem 3rem;
		background: linear-gradient(135deg, var(--cyber-pink), var(--cyber-green));
		color: white;
		border: none;
		border-radius: 50px;
		font-size: 1.2rem;
		font-weight: bold;
		cursor: pointer;
		transition: all 0.3s ease;
		box-shadow: 0 5px 20px rgba(255, 0, 128, 0.4);
	}
	
	.start-battle-btn:hover:not(:disabled) {
		transform: translateY(-3px);
		box-shadow: 0 8px 30px rgba(255, 0, 128, 0.6);
	}
	
	.start-battle-btn:disabled {
		opacity: 0.5;
		cursor: not-allowed;
		transform: none;
	}
	
	/* Battle Phase Styles */
	.battle-phase {
		height: 100%;
		display: flex;
		flex-direction: column;
		gap: 1.5rem;
	}
	
	.battle-arena-animation {
		display: grid;
		grid-template-columns: 1fr auto 1fr;
		gap: 2rem;
		align-items: center;
		justify-content: center;
		min-height: 300px;
	}
	
	.chef-animation {
		text-align: center;
		padding: 2rem;
		background: var(--md-surface-variant);
		border-radius: 15px;
		border: 2px solid rgba(255, 255, 255, 0.1);
		transition: all 0.3s ease;
	}
	
	.chef-animation.winner {
		border-color: var(--cyber-green);
		box-shadow: 0 0 30px rgba(0, 255, 65, 0.5);
		animation: winner-glow 1s infinite alternate;
	}
	
	@keyframes winner-glow {
		from { box-shadow: 0 0 20px rgba(0, 255, 65, 0.5); }
		to { box-shadow: 0 0 40px rgba(0, 255, 65, 0.8); }
	}
	
	.chef-sprite {
		font-size: 4rem;
		margin-bottom: 1rem;
		animation: chef-bounce 1s infinite alternate;
	}
	
	@keyframes chef-bounce {
		from { transform: translateY(0); }
		to { transform: translateY(-10px); }
	}
	
	.chef-name {
		font-weight: bold;
		color: var(--md-on-surface);
		margin-bottom: 0.5rem;
	}
	
	.chef-recipe {
		color: var(--cyber-green);
		font-style: italic;
		margin-bottom: 1rem;
		min-height: 2rem;
	}
	
	.cooking-animation {
		height: 50px;
		display: flex;
		align-items: center;
		justify-content: center;
	}
	
	.cooking-effect {
		font-size: 2rem;
		animation: cooking-flame 0.5s infinite alternate;
	}
	
	@keyframes cooking-flame {
		from { transform: scale(1); opacity: 0.8; }
		to { transform: scale(1.2); opacity: 1; }
	}
	
	.battle-effects {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1rem;
	}
	
	.vs-animated {
		font-size: 3rem;
		animation: vs-spin 2s linear infinite;
	}
	
	@keyframes vs-spin {
		from { transform: rotate(0deg); }
		to { transform: rotate(360deg); }
	}
	
	.battle-spark {
		font-size: 2rem;
		animation: sparkle 1s infinite alternate;
	}
	
	@keyframes sparkle {
		from { opacity: 0.5; transform: scale(0.8); }
		to { opacity: 1; transform: scale(1.2); }
	}
	
	.battle-explosion {
		font-size: 2.5rem;
		animation: explode 0.5s infinite alternate;
	}
	
	@keyframes explode {
		from { transform: scale(1); }
		to { transform: scale(1.3); }
	}
	
	.battle-log {
		background: var(--md-surface-variant);
		border-radius: 10px;
		padding: 1rem;
		max-height: 200px;
		overflow-y: auto;
	}
	
	.log-entries {
		display: flex;
		flex-direction: column;
		gap: 0.25rem;
	}
	
	.log-entry {
		padding: 0.5rem;
		background: rgba(0, 255, 255, 0.05);
		border-left: 3px solid var(--cyber-cyan);
		color: var(--md-on-surface);
		font-size: 0.9rem;
		animation: log-appear 0.5s ease-out;
	}
	
	@keyframes log-appear {
		from { 
			opacity: 0; 
			transform: translateX(-20px);
		}
		to { 
			opacity: 1; 
			transform: translateX(0);
		}
	}
	
	/* Results Phase Styles */
	.results-phase {
		height: 100%;
		display: flex;
		flex-direction: column;
		gap: 1.5rem;
	}
	
	.winner-announcement {
		text-align: center;
		padding: 2rem;
		background: linear-gradient(135deg, rgba(255, 215, 0, 0.1), rgba(0, 255, 65, 0.1));
		border-radius: 15px;
		border: 2px solid rgba(255, 215, 0, 0.3);
	}
	
	.winner-announcement h2 {
		color: var(--cyber-green);
		margin-bottom: 2rem;
		text-shadow: 0 0 20px rgba(0, 255, 65, 0.5);
	}
	
	.winner-display {
		display: flex;
		justify-content: center;
		align-items: center;
		gap: 2rem;
	}
	
	.winner-chef {
		text-align: center;
		padding: 2rem;
		background: var(--md-surface-variant);
		border-radius: 15px;
		border: 2px solid var(--cyber-green);
		box-shadow: 0 0 30px rgba(0, 255, 65, 0.3);
	}
	
	.winner-trophy {
		font-size: 3rem;
		margin-bottom: 1rem;
		animation: trophy-shine 2s infinite alternate;
	}
	
	@keyframes trophy-shine {
		from { transform: scale(1) rotate(-5deg); }
		to { transform: scale(1.1) rotate(5deg); }
	}
	
	.chef-sprite-large {
		font-size: 5rem;
		margin-bottom: 1rem;
	}
	
	.winner-chef h3 {
		color: var(--cyber-green);
		margin-bottom: 0.5rem;
		font-size: 1.5rem;
	}
	
	.winning-recipe {
		color: var(--md-on-surface);
		font-style: italic;
		font-size: 1.1rem;
	}
	
	.final-battle-log {
		background: var(--md-surface-variant);
		border-radius: 10px;
		padding: 1rem;
		max-height: 200px;
		overflow-y: auto;
	}
	
	.final-battle-log h4 {
		color: var(--cyber-cyan);
		margin-bottom: 0.5rem;
	}
	
	.results-actions {
		display: flex;
		gap: 1rem;
		justify-content: center;
	}
	
	.new-battle-btn, .close-battle-btn {
		padding: 1rem 2rem;
		border: none;
		border-radius: 25px;
		font-weight: bold;
		cursor: pointer;
		transition: all 0.3s ease;
	}
	
	.new-battle-btn {
		background: var(--cyber-green);
		color: white;
	}
	
	.new-battle-btn:hover {
		background: var(--cyber-cyan);
		transform: translateY(-2px);
	}
	
	.close-battle-btn {
		background: var(--cyber-pink);
		color: white;
	}
	
	.close-battle-btn:hover {
		background: var(--cyber-green);
		transform: translateY(-2px);
	}
	
	/* Voting System Styles */
	.voting-section {
		background: linear-gradient(135deg, rgba(0, 255, 65, 0.1), rgba(255, 0, 128, 0.1));
		border-radius: 15px;
		padding: 1.5rem;
		margin: 1rem 0;
		border: 2px solid rgba(0, 255, 65, 0.3);
		box-shadow: 0 0 30px rgba(0, 255, 65, 0.2);
	}
	
	.voting-header {
		text-align: center;
		margin-bottom: 2rem;
	}
	
	.voting-header h3 {
		color: var(--cyber-green);
		font-size: 1.5rem;
		margin-bottom: 1rem;
		text-shadow: 0 0 15px rgba(0, 255, 65, 0.5);
		animation: voting-glow 2s infinite alternate;
	}
	
	@keyframes voting-glow {
		from { text-shadow: 0 0 15px rgba(0, 255, 65, 0.5); }
		to { text-shadow: 0 0 25px rgba(0, 255, 65, 0.8); }
	}
	
	.voting-timer {
		display: flex;
		justify-content: space-between;
		align-items: center;
		background: var(--md-surface-variant);
		border-radius: 10px;
		padding: 1rem;
		border: 1px solid rgba(0, 255, 65, 0.3);
	}
	
	.timer-display {
		color: var(--cyber-cyan);
		font-weight: bold;
		font-size: 1.1rem;
	}
	
	.vote-count {
		color: var(--cyber-pink);
		font-weight: bold;
		font-size: 1.1rem;
	}
	
	.voting-arena {
		display: grid;
		grid-template-columns: 1fr auto 1fr;
		gap: 2rem;
		align-items: center;
		margin-bottom: 1.5rem;
	}
	
	.chef-voting-card {
		background: var(--md-surface-variant);
		border-radius: 15px;
		padding: 1.5rem;
		border: 2px solid rgba(255, 255, 255, 0.1);
		transition: all 0.3s ease;
		position: relative;
		overflow: hidden;
	}
	
	.chef-voting-card.voted {
		border-color: var(--cyber-cyan);
		box-shadow: 0 0 20px rgba(0, 255, 255, 0.3);
	}
	
	.chef-voting-card.winner {
		border-color: var(--cyber-green);
		box-shadow: 0 0 30px rgba(0, 255, 65, 0.5);
		animation: winner-pulse 2s infinite alternate;
	}
	
	@keyframes winner-pulse {
		from { transform: scale(1); box-shadow: 0 0 20px rgba(0, 255, 65, 0.5); }
		to { transform: scale(1.02); box-shadow: 0 0 40px rgba(0, 255, 65, 0.8); }
	}
	
	.chef-voting-card::before {
		content: '';
		position: absolute;
		top: 0;
		left: -100%;
		width: 100%;
		height: 100%;
		background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
		transition: left 0.5s ease;
	}
	
	.chef-voting-card:hover::before {
		left: 100%;
	}
	
	.chef-info {
		text-align: center;
		margin-bottom: 1.5rem;
	}
	
	.chef-avatar {
		font-size: 3rem;
		margin-bottom: 0.5rem;
		animation: avatar-bounce 2s infinite alternate;
	}
	
	@keyframes avatar-bounce {
		from { transform: translateY(0); }
		to { transform: translateY(-5px); }
	}
	
	.chef-info h4 {
		color: var(--md-on-surface);
		margin-bottom: 0.5rem;
		font-size: 1.2rem;
	}
	
	.recipe-preview {
		color: var(--cyber-green);
		font-style: italic;
		font-size: 0.9rem;
		margin: 0;
		min-height: 2rem;
	}
	
	.vote-section {
		text-align: center;
	}
	
	.vote-count-display {
		margin-bottom: 1rem;
	}
	
	.vote-number {
		display: block;
		font-size: 2.5rem;
		font-weight: bold;
		color: var(--cyber-pink);
		text-shadow: 0 0 10px rgba(255, 0, 128, 0.5);
	}
	
	.vote-label {
		display: block;
		font-size: 0.9rem;
		color: var(--md-on-surface-variant);
		text-transform: uppercase;
		letter-spacing: 1px;
	}
	
	.vote-btn {
		width: 100%;
		padding: 1rem;
		background: linear-gradient(135deg, var(--cyber-green), var(--cyber-cyan));
		color: white;
		border: none;
		border-radius: 10px;
		font-weight: bold;
		cursor: pointer;
		transition: all 0.3s ease;
		text-transform: uppercase;
		letter-spacing: 1px;
		position: relative;
		overflow: hidden;
	}
	
	.vote-btn:hover:not(:disabled) {
		transform: translateY(-2px);
		box-shadow: 0 5px 20px rgba(0, 255, 65, 0.4);
	}
	
	.vote-btn:disabled {
		background: var(--md-surface-variant);
		color: var(--md-on-surface-variant);
		cursor: not-allowed;
		transform: none;
	}
	
	.vote-btn.voted {
		background: linear-gradient(135deg, var(--cyber-cyan), var(--cyber-pink));
		animation: voted-success 0.5s ease;
	}
	
	@keyframes voted-success {
		0% { transform: scale(1); }
		50% { transform: scale(1.05); }
		100% { transform: scale(1); }
	}
	
	.voting-vs {
		font-size: 2rem;
		font-weight: bold;
		color: var(--cyber-pink);
		text-shadow: 0 0 20px rgba(255, 0, 128, 0.8);
		animation: vs-pulse 1.5s infinite alternate;
	}
	
	@keyframes vs-pulse {
		from { transform: scale(1); }
		to { transform: scale(1.1); }
	}
	
	.voted-confirmation {
		text-align: center;
		padding: 1rem;
		background: rgba(0, 255, 255, 0.1);
		border-radius: 10px;
		border: 1px solid var(--cyber-cyan);
		color: var(--cyber-cyan);
		font-weight: bold;
	}
	
	/* Voting Results Styles */
	.voting-results {
		text-align: center;
		margin-bottom: 2rem;
	}
	
	.voting-results h2 {
		color: var(--cyber-green);
		margin-bottom: 2rem;
		text-shadow: 0 0 20px rgba(0, 255, 65, 0.5);
	}
	
	.final-vote-display {
		display: grid;
		grid-template-columns: 1fr auto 1fr;
		gap: 2rem;
		align-items: center;
		margin-bottom: 2rem;
	}
	
	.vote-result-card {
		background: var(--md-surface-variant);
		border-radius: 15px;
		padding: 2rem;
		border: 2px solid rgba(255, 255, 255, 0.1);
		transition: all 0.3s ease;
	}
	
	.vote-result-card.winner {
		border-color: var(--cyber-green);
		box-shadow: 0 0 40px rgba(0, 255, 65, 0.5);
		animation: final-winner-glow 2s infinite alternate;
	}
	
	@keyframes final-winner-glow {
		from { 
			transform: scale(1); 
			box-shadow: 0 0 30px rgba(0, 255, 65, 0.5);
		}
		to { 
			transform: scale(1.03); 
			box-shadow: 0 0 50px rgba(0, 255, 65, 0.8);
		}
	}
	
	.chef-avatar-large {
		font-size: 4rem;
		margin-bottom: 1rem;
	}
	
	.vote-result-card h3 {
		color: var(--md-on-surface);
		margin-bottom: 1rem;
		font-size: 1.5rem;
	}
	
	.vote-stats {
		margin-bottom: 1rem;
	}
	
	.vote-number-large {
		font-size: 3rem;
		font-weight: bold;
		color: var(--cyber-pink);
		text-shadow: 0 0 15px rgba(255, 0, 128, 0.5);
		display: block;
	}
	
	.vote-label-large {
		font-size: 1rem;
		color: var(--md-on-surface-variant);
		text-transform: uppercase;
		letter-spacing: 2px;
		display: block;
		margin-bottom: 0.5rem;
	}
	
	.vote-percentage {
		font-size: 1.5rem;
		font-weight: bold;
		color: var(--cyber-green);
		text-shadow: 0 0 10px rgba(0, 255, 65, 0.5);
	}
	
	.recipe-result {
		color: var(--cyber-cyan);
		font-style: italic;
		margin-top: 1rem;
	}
	
	.results-divider {
		text-align: center;
	}
	
	.winner-announcement-text {
		font-size: 2rem;
		font-weight: bold;
		color: var(--cyber-green);
		text-shadow: 0 0 25px rgba(0, 255, 65, 0.8);
		animation: winner-text-glow 2s infinite alternate;
	}
	
	@keyframes winner-text-glow {
		from { 
			transform: scale(1); 
			text-shadow: 0 0 25px rgba(0, 255, 65, 0.8);
		}
		to { 
			transform: scale(1.05); 
			text-shadow: 0 0 35px rgba(0, 255, 65, 1);
		}
	}
	
	.democracy-message {
		background: linear-gradient(135deg, rgba(0, 255, 65, 0.1), rgba(255, 0, 128, 0.1));
		border-radius: 15px;
		padding: 1.5rem;
		border: 1px solid rgba(0, 255, 65, 0.3);
	}
	
	.democracy-message p {
		margin: 0.5rem 0;
		color: var(--md-on-surface);
		font-size: 1.1rem;
	}
	
	.democracy-message p:first-child {
		color: var(--cyber-green);
		font-weight: bold;
		font-size: 1.2rem;
	}
	
	/* Scrollbar styling */
	.battle-content::-webkit-scrollbar,
	.battle-log::-webkit-scrollbar,
	.final-battle-log::-webkit-scrollbar {
		width: 6px;
	}
	
	.battle-content::-webkit-scrollbar-track,
	.battle-log::-webkit-scrollbar-track,
	.final-battle-log::-webkit-scrollbar-track {
		background: var(--md-surface-variant);
	}
	
	.battle-content::-webkit-scrollbar-thumb,
	.battle-log::-webkit-scrollbar-thumb,
	.final-battle-log::-webkit-scrollbar-thumb {
		background: var(--cyber-pink);
		border-radius: 3px;
	}
	
	.battle-content::-webkit-scrollbar-thumb:hover,
		.battle-log::-webkit-scrollbar-thumb:hover,
		.final-battle-log::-webkit-scrollbar-thumb:hover {
			background: var(--cyber-green);
		}
		
		/* Custom Ingredient Styles */
		.custom-ingredient-section {
			margin-top: 1rem;
			padding: 1rem;
			background: rgba(0, 255, 65, 0.05);
			border-radius: 10px;
			border: 1px dashed rgba(0, 255, 65, 0.3);
		}
		
		.add-custom-btn {
			background: linear-gradient(135deg, var(--cyber-green), var(--cyber-cyan));
			color: var(--md-on-surface);
			border: none;
			padding: 0.75rem 1.5rem;
			border-radius: 25px;
			font-weight: bold;
			cursor: pointer;
			transition: all 0.3s ease;
			box-shadow: 0 4px 15px rgba(0, 255, 65, 0.3);
			width: 100%;
			font-size: 0.9rem;
		}
		
		.add-custom-btn:hover {
			transform: translateY(-2px);
			box-shadow: 0 6px 20px rgba(0, 255, 65, 0.4);
			background: linear-gradient(135deg, var(--cyber-cyan), var(--cyber-green));
		}
		
		.custom-input-group {
			display: flex;
			gap: 0.5rem;
			margin-top: 1rem;
			align-items: center;
		}
		
		.custom-ingredient-input {
			flex: 1;
			padding: 0.75rem;
			border: 2px solid var(--cyber-green);
			border-radius: 10px;
			background: var(--md-surface);
			color: var(--md-on-surface);
			font-size: 0.9rem;
			transition: all 0.3s ease;
		}
		
		.custom-ingredient-input:focus {
			outline: none;
			border-color: var(--cyber-cyan);
			box-shadow: 0 0 15px rgba(0, 255, 255, 0.3);
		}
		
		.custom-ingredient-input::placeholder {
			color: var(--md-on-surface-variant);
			font-style: italic;
		}
		
		.add-ingredient-btn {
			background: var(--cyber-green);
			color: var(--md-on-surface);
			border: none;
			padding: 0.75rem 1rem;
			border-radius: 10px;
			font-weight: bold;
			cursor: pointer;
			transition: all 0.3s ease;
			white-space: nowrap;
		}
		
		.add-ingredient-btn:hover:not(:disabled) {
			background: var(--cyber-cyan);
			transform: translateY(-1px);
		}
		
		.add-ingredient-btn:disabled {
			background: var(--md-surface-variant);
			color: var(--md-on-surface-variant);
			cursor: not-allowed;
			opacity: 0.6;
		}
		
		.cancel-btn {
			background: var(--cyber-pink);
			color: var(--md-on-surface);
			border: none;
			padding: 0.75rem 1rem;
			border-radius: 10px;
			font-weight: bold;
			cursor: pointer;
			transition: all 0.3s ease;
			white-space: nowrap;
		}
		
		.cancel-btn:hover {
			background: #ff1744;
			transform: translateY(-1px);
		}
		
		/* Street Fighter Battle Styles */
		.street-fighter-battle {
			background: linear-gradient(135deg, #1a1a2e, #16213e);
			border-radius: 15px;
			padding: 1.5rem;
			border: 2px solid var(--cyber-green);
			box-shadow: 0 0 30px rgba(0, 255, 65, 0.3);
		}
		
		.battle-hud {
			display: grid;
			grid-template-columns: 1fr auto 1fr;
			gap: 2rem;
			margin-bottom: 2rem;
			align-items: center;
		}
		
		.health-bar-container {
			position: relative;
		}
		
		.chef-info {
			display: flex;
			justify-content: space-between;
			align-items: center;
			margin-bottom: 0.5rem;
		}
		
		.chef-name-hud {
			color: var(--cyber-green);
			font-weight: bold;
			font-size: 1.1rem;
			text-shadow: 0 0 10px rgba(0, 255, 65, 0.5);
		}
		
		.health-text {
			color: var(--cyber-cyan);
			font-weight: bold;
			font-size: 1rem;
		}
		
		.health-bar-bg {
			width: 100%;
			height: 25px;
			background: rgba(255, 255, 255, 0.1);
			border: 2px solid rgba(255, 255, 255, 0.3);
			border-radius: 15px;
			overflow: hidden;
			position: relative;
		}
		
		.health-bar {
			height: 100%;
			transition: width 0.3s ease, background 0.3s ease;
			border-radius: 13px;
			position: relative;
			overflow: hidden;
		}
		
		.health-bar::before {
			content: '';
			position: absolute;
			top: 0;
			left: 0;
			right: 0;
			bottom: 0;
			background: linear-gradient(180deg, rgba(255, 255, 255, 0.3), transparent);
		}
		
		.left-health-bar {
			background: linear-gradient(90deg, #ff4444, #ff6666);
			box-shadow: 0 0 20px rgba(255, 68, 68, 0.5);
		}
		
		.right-health-bar {
			background: linear-gradient(90deg, #4444ff, #6666ff);
			box-shadow: 0 0 20px rgba(68, 68, 255, 0.5);
		}
		
		.special-ready {
			position: absolute;
			top: -25px;
			left: 50%;
			transform: translateX(-50%);
			background: linear-gradient(135deg, var(--cyber-pink), var(--cyber-green));
			color: white;
			padding: 0.25rem 0.75rem;
			border-radius: 20px;
			font-size: 0.8rem;
			font-weight: bold;
			animation: special-pulse 1s infinite alternate;
		}
		
		@keyframes special-pulse {
			from { transform: translateX(-50%) scale(1); }
			to { transform: translateX(-50%) scale(1.1); }
		}
		
		.battle-timer {
			text-align: center;
		}
		
		.vs-display {
			font-size: 3rem;
			font-weight: bold;
			color: var(--cyber-pink);
			text-shadow: 0 0 20px rgba(255, 0, 128, 0.8);
			animation: vs-glow 1.5s infinite alternate;
		}
		
		@keyframes vs-glow {
			from { transform: scale(1); text-shadow: 0 0 20px rgba(255, 0, 128, 0.8); }
			to { transform: scale(1.1); text-shadow: 0 0 30px rgba(255, 0, 128, 1); }
		}
		
		.round-display {
			color: var(--cyber-cyan);
			font-weight: bold;
			font-size: 1rem;
			margin-top: 0.5rem;
		}
		
		.battle-arena-street {
			display: grid;
			grid-template-columns: 1fr auto 1fr;
			gap: 2rem;
			align-items: center;
			min-height: 200px;
			background: linear-gradient(180deg, rgba(0, 255, 65, 0.1), rgba(255, 0, 128, 0.1));
			border-radius: 15px;
			padding: 2rem;
			border: 1px solid rgba(0, 255, 65, 0.3);
			position: relative;
		}
		
		.fighter-sprite {
			text-align: center;
			transition: transform 0.3s ease;
		}
		
		.fighter-sprite.attacking {
			animation: attack-animation 0.8s ease;
		}
		
		@keyframes attack-animation {
			0% { transform: translateX(0); }
			50% { transform: translateX(20px); }
			100% { transform: translateX(0); }
		}
		
		.right-fighter.attacking {
			animation: attack-animation-right 0.8s ease;
		}
		
		@keyframes attack-animation-right {
			0% { transform: translateX(0); }
			50% { transform: translateX(-20px); }
			100% { transform: translateX(0); }
		}
		
		.chef-character {
			font-size: 4rem;
			margin-bottom: 0.5rem;
			filter: drop-shadow(0 0 10px rgba(0, 255, 65, 0.5));
		}
		
		.fighter-name {
			color: var(--md-on-surface);
			font-weight: bold;
			font-size: 1.2rem;
		}
		
		.attack-text {
			position: absolute;
			top: -30px;
			font-weight: bold;
			font-size: 1rem;
			text-transform: uppercase;
			letter-spacing: 1px;
			animation: attack-text-float 1s ease-out forwards;
			z-index: 10;
		}
		
		.left-attack-text {
			color: #ff4444;
			text-shadow: 0 0 10px rgba(255, 68, 68, 0.8);
			right: 20%;
		}
		
		.right-attack-text {
			color: #4444ff;
			text-shadow: 0 0 10px rgba(68, 68, 255, 0.8);
			left: 20%;
		}
		
		@keyframes attack-text-float {
			0% { 
				transform: translateY(0) scale(0.5); 
				opacity: 0; 
			}
			50% { 
				transform: translateY(-20px) scale(1.2); 
				opacity: 1; 
			}
			100% { 
				transform: translateY(-40px) scale(1); 
				opacity: 0; 
			}
		}
		
		.battle-center-effects {
			font-size: 3rem;
			text-align: center;
			animation: effect-pulse 0.5s ease;
		}
		
		@keyframes effect-pulse {
			0% { transform: scale(0.5); opacity: 0; }
			50% { transform: scale(1.2); opacity: 1; }
			100% { transform: scale(1); opacity: 0.8; }
		}
		
		.collision-effect {
			animation: collision-burst 0.5s ease;
		}
		
		@keyframes collision-burst {
			0% { transform: scale(0) rotate(0deg); }
			50% { transform: scale(1.5) rotate(180deg); }
			100% { transform: scale(1) rotate(360deg); }
		}
		
		.damage-number {
			position: absolute;
			font-weight: bold;
			font-size: 1.5rem;
			pointer-events: none;
			animation: damage-float 2s ease-out forwards;
			z-index: 10;
		}
		
		.damage-number.left {
			color: #ff4444;
			text-shadow: 0 0 10px rgba(255, 68, 68, 0.8);
			right: 25%;
		}
		
		.damage-number.right {
			color: #4444ff;
			text-shadow: 0 0 10px rgba(68, 68, 255, 0.8);
			left: 25%;
		}
		
		.damage-number.special {
			font-size: 2rem;
			color: var(--cyber-pink);
			text-shadow: 0 0 20px rgba(255, 0, 128, 0.8);
		}
		
		@keyframes damage-float {
			0% { 
				transform: translateY(0) scale(0.5);
				opacity: 1;
			}
			50% { 
				transform: translateY(-30px) scale(1.2);
				opacity: 1;
			}
			100% { 
				transform: translateY(-60px) scale(1);
				opacity: 0;
			}
		}
		
		.battle-log-container {
			margin-top: 2rem;
			max-height: 150px;
			overflow-y: auto;
		}
		
		.battle-log {
			background: rgba(0, 0, 0, 0.3);
			border-radius: 10px;
			padding: 1rem;
			border: 1px solid rgba(0, 255, 65, 0.3);
		}
		
		.log-entry {
			color: var(--md-on-surface);
			font-size: 0.9rem;
			margin-bottom: 0.25rem;
			padding: 0.25rem;
			border-left: 2px solid transparent;
			transition: all 0.3s ease;
		}
		
		.log-entry:hover {
			border-left-color: var(--cyber-green);
			padding-left: 0.5rem;
		}
		
		/* Responsive adjustments */
		@media (max-width: 768px) {
			.battle-hud {
				grid-template-columns: 1fr;
				gap: 1rem;
			}
			
			.battle-arena-street {
				grid-template-columns: 1fr auto 1fr;
				gap: 1rem;
				padding: 1rem;
			}
			
			.chef-character {
				font-size: 3rem;
			}
			
			.vs-display {
				font-size: 2rem;
			}
		}
	
	/* Recipe Info Modal Styles */
	.recipe-info-btn {
		background: transparent;
		border: none;
		color: var(--cyber-green);
		cursor: pointer;
		font-size: 1rem;
		padding: 0.25rem;
		margin-left: 0.5rem;
		border-radius: 4px;
		transition: all 0.2s ease;
	}
	
	.recipe-info-btn:hover {
		background: rgba(0, 255, 65, 0.1);
		transform: scale(1.1);
	}
	
	.recipe-info-container {
		display: flex;
		align-items: center;
		justify-content: space-between;
	}
	
	.winning-recipe-container {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 0.5rem;
	}
	
	.recipe-result-container {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 0.5rem;
	}
	
	.recipe-info-overlay {
		position: fixed;
		top: 0;
		left: 0;
		right: 0;
		bottom: 0;
		background: rgba(0, 0, 0, 0.8);
		display: flex;
		align-items: center;
		justify-content: center;
		z-index: 1000;
		backdrop-filter: blur(4px);
	}
	
	.recipe-info-modal {
		background: var(--md-surface);
		border: 2px solid var(--cyber-green);
		border-radius: 12px;
		max-width: 600px;
		max-height: 80vh;
		width: 90%;
		overflow-y: auto;
		box-shadow: 0 0 30px rgba(0, 255, 65, 0.3);
	}
	
	.recipe-info-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1.5rem;
		border-bottom: 1px solid rgba(0, 255, 65, 0.3);
		background: rgba(0, 255, 65, 0.05);
		border-radius: 12px 12px 0 0;
	}
	
	.recipe-info-header h2 {
		color: var(--cyber-green);
		margin: 0;
		font-size: 1.5rem;
	}
	
	.recipe-info-content {
		padding: 1.5rem;
	}
	
	.recipe-title {
		margin-bottom: 1.5rem;
		text-align: center;
	}
	
	.recipe-title h3 {
		color: var(--cyber-cyan);
		margin: 0 0 0.5rem 0;
		font-size: 1.3rem;
	}
	
	.recipe-meta {
		display: flex;
		justify-content: center;
		gap: 1rem;
		font-size: 0.9rem;
	}
	
	.recipe-meta .time,
	.recipe-meta .difficulty {
		background: rgba(0, 255, 65, 0.1);
		padding: 0.25rem 0.75rem;
		border-radius: 20px;
		border: 1px solid rgba(0, 255, 65, 0.3);
	}
	
	.recipe-section {
		margin-bottom: 1.5rem;
	}
	
	.recipe-section h4 {
		color: var(--cyber-green);
		margin: 0 0 1rem 0;
		font-size: 1.1rem;
	}
	
	.ingredients-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
		gap: 0.75rem;
	}
	
	.ingredient-item {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		padding: 0.5rem;
		background: rgba(255, 255, 255, 0.05);
		border-radius: 6px;
		border: 1px solid rgba(255, 255, 255, 0.1);
	}
	
	.ingredient-emoji {
		font-size: 1.2rem;
	}
	
	.ingredient-name {
		color: var(--md-on-surface);
		font-weight: 500;
		flex: 1;
	}
	
	.ingredient-quantity {
		color: var(--cyber-pink);
		font-size: 0.85rem;
		font-style: italic;
	}
	
	.steps-list {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
	}
	
	.step-item {
		display: flex;
		align-items: flex-start;
		gap: 1rem;
		padding: 0.75rem;
		background: rgba(255, 255, 255, 0.05);
		border-radius: 6px;
		border: 1px solid rgba(255, 255, 255, 0.1);
	}
	
	.step-number {
		background: var(--cyber-green);
		color: var(--md-surface);
		width: 24px;
		height: 24px;
		border-radius: 50%;
		display: flex;
		align-items: center;
		justify-content: center;
		font-weight: bold;
		font-size: 0.8rem;
		flex-shrink: 0;
	}
	
	.step-text {
		color: var(--md-on-surface);
		line-height: 1.4;
	}
	
	.recipe-info-actions {
		padding: 1rem 1.5rem;
		border-top: 1px solid rgba(0, 255, 65, 0.3);
		background: rgba(0, 255, 65, 0.05);
		border-radius: 0 0 12px 12px;
		text-align: center;
	}
	
	.close-recipe-btn {
		background: var(--cyber-green);
		color: var(--md-surface);
		border: none;
		padding: 0.75rem 2rem;
		border-radius: 6px;
		cursor: pointer;
		font-weight: bold;
		transition: all 0.2s ease;
	}
	
	.close-recipe-btn:hover {
		background: var(--cyber-cyan);
		transform: translateY(-1px);
	}
	</style>
