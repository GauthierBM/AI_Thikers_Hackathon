<script>
	export let visible = false;
	export let onEmojiGenerated;
	
	let prompt = '';
	let isGenerating = false;
	let generatedEmoji = null;
	let error = null;
	let generationSteps = 20;
	let guidance = 5.0;
	
	// API URL from environment
	const GENMOJI_API_URL = import.meta.env.VITE_GENMOJI_API_URL || 'http://localhost:8001';
	
	async function generateCustomEmoji() {
		if (!prompt.trim()) {
			error = 'Please enter a description for your emoji';
			return;
		}
		
		isGenerating = true;
		error = null;
		generatedEmoji = null;
		
		try {
			const response = await fetch(`${GENMOJI_API_URL}/generate`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({
					prompt: prompt.trim(),
					steps: generationSteps,
					guidance: guidance,
					seed: 42,
					width: 160,
					height: 160
				})
			});
			
			const data = await response.json();
			
			if (data.success) {
				generatedEmoji = `data:image/png;base64,${data.emoji_data}`;
			} else {
				error = data.message || 'Failed to generate emoji';
			}
		} catch (err) {
			error = 'Error connecting to emoji generation service';
			console.error('Emoji generation error:', err);
		} finally {
			isGenerating = false;
		}
	}
	
	function useGeneratedEmoji() {
		if (generatedEmoji && onEmojiGenerated) {
			// Convert image data to a simple emoji representation
			// For now, we'll use a special custom emoji indicator
			onEmojiGenerated('🎨');
			closeModal();
		}
	}
	
	function closeModal() {
		visible = false;
		prompt = '';
		generatedEmoji = null;
		error = null;
	}
	
	function handleKeyPress(event) {
		if (event.key === 'Enter' && !event.shiftKey) {
			event.preventDefault();
			generateCustomEmoji();
		}
	}
</script>

{#if visible}
	<div class="emoji-generator-overlay" on:click={closeModal}>
		<div class="emoji-generator" on:click|stopPropagation>
			<div class="emoji-generator-header">
				<h2>🎨 Create Custom Emoji</h2>
				<button class="close-btn" on:click={closeModal}>✕</button>
			</div>
			
			<div class="emoji-generator-content">
				<div class="input-section">
					<label for="emoji-prompt">Describe your emoji:</label>
					<textarea 
						id="emoji-prompt"
						bind:value={prompt}
						placeholder="e.g., 'flying pig with white wings', 'handsome horse in black suit', 'rainbow popsicle'..."
						on:keypress={handleKeyPress}
						disabled={isGenerating}
					></textarea>
					
					<div class="generation-controls">
						<div class="control-group">
							<label for="steps">Steps: {generationSteps}</label>
							<input 
								id="steps"
								type="range" 
								min="10" 
								max="50" 
								bind:value={generationSteps}
								disabled={isGenerating}
							/>
						</div>
						
						<div class="control-group">
							<label for="guidance">Guidance: {guidance.toFixed(1)}</label>
							<input 
								id="guidance"
								type="range" 
								min="1.0" 
								max="10.0" 
								step="0.1"
								bind:value={guidance}
								disabled={isGenerating}
							/>
						</div>
					</div>
					
					<button 
						class="generate-btn"
						on:click={generateCustomEmoji}
						disabled={isGenerating || !prompt.trim()}
					>
						{#if isGenerating}
							<div class="loading-spinner"></div>
							Generating...
						{:else}
							🎨 Generate Emoji
						{/if}
					</button>
				</div>
				
				<div class="result-section">
					{#if error}
						<div class="error-message">
							<span class="error-icon">⚠️</span>
							{error}
						</div>
					{:else if generatedEmoji}
						<div class="generated-emoji-container">
							<h3>Your Custom Emoji:</h3>
							<div class="generated-emoji">
								<img src={generatedEmoji} alt="Generated emoji" />
							</div>
							<div class="emoji-actions">
								<button class="use-btn" on:click={useGeneratedEmoji}>
									✅ Use This Emoji
								</button>
								<button class="regenerate-btn" on:click={generateCustomEmoji}>
									🔄 Regenerate
								</button>
							</div>
						</div>
					{:else if !isGenerating}
						<div class="placeholder">
							<div class="placeholder-icon">🎨</div>
							<p>Enter a description above and click generate to create your custom emoji!</p>
							<div class="example-prompts">
								<h4>Example prompts:</h4>
								<ul>
									<li>"flying pig with white wings"</li>
									<li>"handsome horse in black suit"</li>
									<li>"rainbow popsicle"</li>
									<li>"teddy bear in space suit"</li>
								</ul>
							</div>
						</div>
					{/if}
				</div>
			</div>
		</div>
	</div>
{/if}

<style>
	.emoji-generator-overlay {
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
	
	.emoji-generator {
		background: var(--md-surface);
		border: 1px solid rgba(0, 255, 65, 0.3);
		border-radius: 16px;
		max-width: 600px;
		max-height: 90vh;
		width: 90vw;
		box-shadow: var(--shadow-4);
		overflow: hidden;
		position: relative;
	}
	
	.emoji-generator::before {
		content: '';
		position: absolute;
		top: 0;
		left: 0;
		right: 0;
		height: 2px;
		background: linear-gradient(90deg, var(--cyber-green), var(--cyber-cyan), var(--cyber-pink));
		animation: scan-line 4s linear infinite;
	}
	
	.emoji-generator-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1.5rem;
		border-bottom: 1px solid rgba(255, 255, 255, 0.1);
	}
	
	.emoji-generator-header h2 {
		margin: 0;
		color: var(--md-on-surface);
		font-size: 1.5rem;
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
	
	.emoji-generator-content {
		padding: 1.5rem;
		max-height: 70vh;
		overflow-y: auto;
	}
	
	.input-section {
		margin-bottom: 2rem;
	}
	
	.input-section label {
		display: block;
		color: var(--md-on-surface);
		font-weight: 500;
		margin-bottom: 0.5rem;
	}
	
	.input-section textarea {
		width: 100%;
		min-height: 100px;
		padding: 0.75rem;
		background: var(--md-surface-variant);
		border: 1px solid rgba(255, 255, 255, 0.2);
		border-radius: 8px;
		color: var(--md-on-surface);
		font-family: inherit;
		font-size: 0.95rem;
		resize: vertical;
		transition: all 0.3s ease;
	}
	
	.input-section textarea:focus {
		outline: none;
		border-color: var(--cyber-cyan);
		box-shadow: 0 0 10px rgba(0, 255, 255, 0.2);
	}
	
	.generation-controls {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 1rem;
		margin: 1rem 0;
	}
	
	.control-group {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
	}
	
	.control-group label {
		color: var(--md-on-surface-variant);
		font-size: 0.875rem;
	}
	
	.control-group input[type="range"] {
		width: 100%;
		accent-color: var(--cyber-green);
	}
	
	.generate-btn {
		width: 100%;
		padding: 1rem;
		background: linear-gradient(135deg, var(--cyber-green), var(--cyber-cyan));
		color: var(--md-surface);
		border: none;
		border-radius: 8px;
		font-size: 1rem;
		font-weight: 600;
		cursor: pointer;
		transition: all 0.3s ease;
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 0.5rem;
	}
	
	.generate-btn:hover:not(:disabled) {
		transform: translateY(-2px);
		box-shadow: 0 5px 20px rgba(0, 255, 65, 0.4);
	}
	
	.generate-btn:disabled {
		opacity: 0.6;
		cursor: not-allowed;
		transform: none;
	}
	
	.loading-spinner {
		width: 16px;
		height: 16px;
		border: 2px solid transparent;
		border-top: 2px solid currentColor;
		border-radius: 50%;
		animation: spin 1s linear infinite;
	}
	
	@keyframes spin {
		to { transform: rotate(360deg); }
	}
	
	.result-section {
		min-height: 200px;
	}
	
	.error-message {
		padding: 1rem;
		background: rgba(255, 0, 128, 0.1);
		border: 1px solid var(--cyber-pink);
		border-radius: 8px;
		color: var(--cyber-pink);
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}
	
	.generated-emoji-container {
		text-align: center;
	}
	
	.generated-emoji-container h3 {
		color: var(--md-on-surface);
		margin-bottom: 1rem;
	}
	
	.generated-emoji {
		display: inline-block;
		padding: 1rem;
		background: var(--md-surface-variant);
		border: 2px solid var(--cyber-green);
		border-radius: 12px;
		margin-bottom: 1rem;
	}
	
	.generated-emoji img {
		width: 80px;
		height: 80px;
		image-rendering: pixelated;
		image-rendering: -moz-crisp-edges;
		image-rendering: crisp-edges;
	}
	
	.emoji-actions {
		display: flex;
		gap: 1rem;
		justify-content: center;
	}
	
	.use-btn {
		padding: 0.75rem 1.5rem;
		background: var(--cyber-green);
		color: var(--md-surface);
		border: none;
		border-radius: 8px;
		font-weight: 600;
		cursor: pointer;
		transition: all 0.3s ease;
	}
	
	.use-btn:hover {
		background: var(--cyber-cyan);
		transform: translateY(-1px);
	}
	
	.regenerate-btn {
		padding: 0.75rem 1.5rem;
		background: var(--md-surface-variant);
		color: var(--md-on-surface);
		border: 1px solid rgba(255, 255, 255, 0.2);
		border-radius: 8px;
		font-weight: 600;
		cursor: pointer;
		transition: all 0.3s ease;
	}
	
	.regenerate-btn:hover {
		border-color: var(--cyber-green);
		color: var(--cyber-green);
	}
	
	.placeholder {
		text-align: center;
		padding: 2rem;
		color: var(--md-on-surface-variant);
	}
	
	.placeholder-icon {
		font-size: 3rem;
		margin-bottom: 1rem;
		opacity: 0.7;
	}
	
	.example-prompts {
		margin-top: 1.5rem;
		text-align: left;
	}
	
	.example-prompts h4 {
		color: var(--cyber-green);
		margin-bottom: 0.5rem;
	}
	
	.example-prompts ul {
		list-style: none;
		padding: 0;
	}
	
	.example-prompts li {
		padding: 0.25rem 0;
		font-style: italic;
		opacity: 0.8;
	}
	
	/* Scrollbar styling */
	.emoji-generator-content::-webkit-scrollbar {
		width: 6px;
	}
	
	.emoji-generator-content::-webkit-scrollbar-track {
		background: var(--md-surface-variant);
	}
	
	.emoji-generator-content::-webkit-scrollbar-thumb {
		background: var(--cyber-green);
		border-radius: 3px;
	}
	
	.emoji-generator-content::-webkit-scrollbar-thumb:hover {
		background: var(--cyber-cyan);
	}
</style>
