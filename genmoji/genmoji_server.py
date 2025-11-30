from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
import os
import base64
import io
import signal
from PIL import Image
import torch
from diffusers import FluxPipeline
import time
import uuid
from huggingface_hub import login
import threading
import sys

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    load_pipeline()
    yield
    # Shutdown (cleanup if needed)
    pass

app = FastAPI(title="Open-Genmoji API", version="1.0.0", lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model for emoji generation
class EmojiRequest(BaseModel):
    prompt: str
    steps: int = 20
    guidance: float = 5.0
    seed: int = 42
    width: int = 160
    height: int = 160

# Response model
class EmojiResponse(BaseModel):
    success: bool
    emoji_data: str = None  # Base64 encoded image
    message: str = None

# Global variables for the pipeline
pipe = None
lora_path = "./lora/flux-dev.safetensors"
model_loading_timeout = 300  # 5 minutes timeout

class TimeoutError(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutError("Model loading timed out")

def load_pipeline():
    """Load the Flux pipeline with LoRA"""
    global pipe
    
    def load_model_with_timeout():
        """Internal function to load model with timeout"""
        try:
            print("Loading Flux pipeline...")
            
            # Check for Hugging Face token
            hf_token = os.environ.get('HF_TOKEN')
            if hf_token:
                print("Authenticating with Hugging Face...")
                login(token=hf_token)
                print("✅ Authentication successful!")
            else:
                print("Warning: No HF_TOKEN found. Using public access (may fail for gated models)")
            
            print("📦 Loading FLUX.1-dev model (this may take 2-5 minutes on CPU)...")
            
            # Try to load the pipeline with better error handling
            try:
                print("🔄 Step 1: Loading base model...")
                pipe = FluxPipeline.from_pretrained(
                    "black-forest-labs/FLUX.1-dev", 
                    torch_dtype=torch.bfloat16,
                    use_safetensors=True
                )
                print("✅ Base model loaded!")
                
                print("🔄 Step 2: Loading LoRA weights...")
                pipe.load_lora_weights(lora_path)
                print("✅ LoRA weights loaded!")
                
                print("🔄 Step 3: Moving to CPU...")
                pipe = pipe.to("cpu")  # Use CPU for compatibility
                print("✅ Pipeline moved to CPU!")
                
                print("🎉 Pipeline loaded successfully!")
                
            except Exception as model_error:
                print(f"❌ Error during model loading: {model_error}")
                print("🔄 Trying with reduced precision...")
                
                # Fallback: try with different settings
                try:
                    pipe = FluxPipeline.from_pretrained(
                        "black-forest-labs/FLUX.1-dev", 
                        torch_dtype=torch.float32,  # Try float32 instead
                        use_safetensors=True
                    )
                    pipe.load_lora_weights(lora_path)
                    pipe = pipe.to("cpu")
                    print("✅ Pipeline loaded with fallback settings!")
                except Exception as fallback_error:
                    print(f"❌ Fallback also failed: {fallback_error}")
                    raise fallback_error
                    
        except Exception as e:
            print(f"❌ Error loading pipeline: {e}")
            print("🔄 Falling back to emoji generation without AI model...")
            print("📝 This will generate basic emoji placeholders instead of AI-generated emojis")
            global pipe
            pipe = None
    
    try:
        # Set up timeout
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(model_loading_timeout)
        
        # Load the model
        load_model_with_timeout()
        
        # Cancel timeout if successful
        signal.alarm(0)
        
    except TimeoutError:
        print(f"⏰ Model loading timed out after {model_loading_timeout} seconds")
        print("🔄 Falling back to emoji generation without AI model...")
        print("📝 The FLUX.1-dev model is very large and may need more memory or time")
        pipe = None
        signal.alarm(0)  # Cancel the alarm
        
    except Exception as e:
        print(f"❌ Unexpected error during model loading: {e}")
        print("🔄 Falling back to emoji generation without AI model...")
        pipe = None
        signal.alarm(0)  # Cancel the alarm

def generate_emoji_image(prompt: str, steps: int = 20, guidance: float = 5.0, seed: int = 42, width: int = 160, height: int = 160):
    """Generate an emoji using the loaded pipeline"""
    if pipe is None:
        # Fallback: create a simple text-based emoji image
        return create_fallback_emoji(prompt)
    
    try:
        # Ensure the prompt contains the trigger word "emoji"
        if "emoji" not in prompt.lower():
            prompt = f"emoji of {prompt}"
        
        # Set seed for reproducibility
        generator = torch.Generator(device="cpu").manual_seed(seed)
        
        # Generate the image
        image = pipe(
            prompt=prompt,
            num_inference_steps=steps,
            guidance_scale=guidance,
            width=width,
            height=height,
            generator=generator
        ).images[0]
        
        return image
    except Exception as e:
        print(f"Error generating emoji: {e}")
        return create_fallback_emoji(prompt)

def create_fallback_emoji(prompt: str):
    """Create a fallback emoji when the pipeline is not available"""
    # Create a simple colored square with text
    from PIL import Image, ImageDraw, ImageFont
    
    # Create a 160x160 image
    img = Image.new('RGB', (160, 160), color='#00ff41')  # Matrix green
    draw = ImageDraw.Draw(img)
    
    # Add a simple emoji-like face or symbol
    # Draw a simple smiley face as fallback
    draw.ellipse([30, 30, 130, 130], fill='#00ff41', outline='#000000', width=3)
    draw.ellipse([50, 60, 70, 80], fill='#000000')  # Left eye
    draw.ellipse([90, 60, 110, 80], fill='#000000')  # Right eye
    draw.arc([50, 90, 110, 120], 0, 180, fill='#000000', width=3)  # Smile
    
    return img

def image_to_base64(image: Image.Image) -> str:
    """Convert PIL Image to base64 string"""
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return img_str

@app.get("/")
async def root():
    return {"message": "Open-Genmoji API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "pipeline_loaded": pipe is not None}

@app.post("/generate", response_model=EmojiResponse)
async def generate_emoji(request: EmojiRequest):
    """Generate a custom emoji based on the prompt"""
    try:
        print(f"Generating emoji with prompt: {request.prompt}")
        
        # Generate the emoji image
        image = generate_emoji_image(
            prompt=request.prompt,
            steps=request.steps,
            guidance=request.guidance,
            seed=request.seed,
            width=request.width,
            height=request.height
        )
        
        # Convert to base64
        emoji_data = image_to_base64(image)
        
        # Save the generated emoji
        timestamp = int(time.time())
        filename = f"generated/emoji_{timestamp}_{uuid.uuid4().hex[:8]}.png"
        image.save(filename)
        
        return EmojiResponse(
            success=True,
            emoji_data=emoji_data,
            message=f"Emoji generated successfully! Saved as {filename}"
        )
        
    except Exception as e:
        print(f"Error in generate_emoji: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/generated/{filename}")
async def get_generated_emoji(filename: str):
    """Serve a generated emoji file"""
    file_path = f"generated/{filename}"
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="image/png")
    else:
        raise HTTPException(status_code=404, detail="Emoji not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
