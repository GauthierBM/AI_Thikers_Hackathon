<script>
	export let onSelect;
	export let visible = false;
	
	// Popular food emojis organized by category
	const foodEmojisByCategory = {
		'Fruits': ['🍎', '🍌', '🍊', '🍋', '🍇', '🍓', '🫐', '🍉', '🍑', '🥝', '🥥', '🥑', '🍈', '🍒', '🍐'],
		'Vegetables': ['🍅', '🥥', '🥑', '🍆', '🥔', '🥕', '🌽', '🌶️', '🥒', '🥬', '🥦', '🧄', '🧅', '🍄'],
		'Proteins': ['🥜', '🌰', '🥚', '🍳', '🥓', '🥩', '🍗', '🍖', '🌭', '🍔', '🍟', '🍕', '🍤', '🦐'],
		'Grains & Breads': ['🍞', '🥐', '🥖', '🥨', '🧀', '🥚', '🍳', '🍝', '🍜', '🍲', '🍛', '🍣', '🍱', '🥟'],
		'Drinks': ['🥛', '🍼', '☕', '🫖', '🍵', '🍶', '🍾', '🍷', '🍸', '🍹', '🍺', '🍻', '🥂', '🥃', '🥤', '🧋', '🧃', '🧉', '🧊'],
		'Desserts': ['🍧', '🍨', '🍦', '🥧', '🧁', '🍰', '🎂', '🍮', '🍭', '🍬', '🍫', '🍿', '🍩', '🍪', '🌰', '🥜', '🍯'],
		'Meals': ['🥪', '🌮', '🌯', '🥗', '🥘', '🥫', '🍤', '🍙', '🍚', '🍘', '🍥', '🥠', '🥮', '🍢', '🍡'],
		'Utensils': ['🍽️', '🍴', '🥄', '🔪', '🥢', '🏺']
	};
	
	function selectEmoji(emoji) {
		if (onSelect) {
			onSelect(emoji);
		}
		visible = false;
	}
</script>

{#if visible}
	<div class="emoji-picker-overlay" on:click={() => visible = false}>
		<div class="emoji-picker" on:click|stopPropagation>
			<div class="emoji-picker-header">
				<h3>Choose a Food Emoji</h3>
				<button class="close-btn" on:click={() => visible = false}>✕</button>
			</div>
			
			<div class="emoji-categories">
				{#each Object.entries(foodEmojisByCategory) as [category, emojis]}
					<div class="category-section">
						<h4>{category}</h4>
						<div class="emoji-grid">
							{#each emojis as emoji}
								<button 
									class="emoji-btn"
									on:click={() => selectEmoji(emoji)}
									title="{emoji} emoji"
								>
									{emoji}
								</button>
							{/each}
						</div>
					</div>
				{/each}
			</div>
		</div>
	</div>
{/if}

<style>
	.emoji-picker-overlay {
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
	
	.emoji-picker {
		background: var(--md-surface);
		border: 1px solid rgba(0, 255, 65, 0.3);
		border-radius: 16px;
		max-width: 500px;
		max-height: 80vh;
		width: 90vw;
		box-shadow: var(--shadow-4);
		overflow: hidden;
		position: relative;
	}
	
	.emoji-picker::before {
		content: '';
		position: absolute;
		top: 0;
		left: 0;
		right: 0;
		height: 2px;
		background: linear-gradient(90deg, var(--cyber-green), var(--cyber-cyan), var(--cyber-pink));
		animation: scan-line 4s linear infinite;
	}
	
	.emoji-picker-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1rem 1.5rem;
		border-bottom: 1px solid rgba(255, 255, 255, 0.1);
	}
	
	.emoji-picker-header h3 {
		margin: 0;
		color: var(--md-on-surface);
		font-size: 1.25rem;
		font-weight: 500;
	}
	
	.close-btn {
		background: none;
		border: none;
		color: var(--md-on-surface-variant);
		font-size: 1.5rem;
		cursor: pointer;
		padding: 0.25rem;
		border-radius: 50%;
		transition: all 0.2s ease;
	}
	
	.close-btn:hover {
		background: rgba(255, 255, 255, 0.1);
		color: var(--cyber-pink);
	}
	
	.emoji-categories {
		max-height: 60vh;
		overflow-y: auto;
		padding: 1rem;
	}
	
	.category-section {
		margin-bottom: 1.5rem;
	}
	
	.category-section h4 {
		color: var(--cyber-green);
		font-size: 0.875rem;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.5px;
		margin: 0 0 0.75rem 0;
	}
	
	.emoji-grid {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(40px, 1fr));
		gap: 0.25rem;
	}
	
	.emoji-btn {
		background: var(--md-surface-variant);
		border: 1px solid transparent;
		border-radius: 8px;
		padding: 0.5rem;
		font-size: 1.25rem;
		cursor: pointer;
		transition: all 0.2s ease;
		display: flex;
		align-items: center;
		justify-content: center;
		min-height: 40px;
	}
	
	.emoji-btn:hover {
		background: rgba(0, 255, 65, 0.1);
		border-color: var(--cyber-green);
		transform: scale(1.1);
		box-shadow: 0 0 10px rgba(0, 255, 65, 0.3);
	}
	
	.emoji-btn:active {
		transform: scale(0.95);
	}
	
	/* Scrollbar styling */
	.emoji-categories::-webkit-scrollbar {
		width: 6px;
	}
	
	.emoji-categories::-webkit-scrollbar-track {
		background: var(--md-surface-variant);
	}
	
	.emoji-categories::-webkit-scrollbar-thumb {
		background: var(--cyber-green);
		border-radius: 3px;
	}
	
	.emoji-categories::-webkit-scrollbar-thumb:hover {
		background: var(--cyber-cyan);
	}
</style>
