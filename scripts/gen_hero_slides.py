"""Generate clean hero slides via Emergent Managed Image Generation (Nano Banana)."""
import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv('/app/backend/.env')


async def generate(prompt: str, out_path: str, session: str):
    api_key = os.getenv('EMERGENT_LLM_KEY')
    chat = LlmChat(
        api_key=api_key,
        session_id=session,
        system_message='You are a professional travel photographer. Output a single high-resolution photograph with no text, no watermark, no border and no UI overlay.',
    )
    chat.with_model('gemini', 'gemini-3.1-flash-image-preview').with_params(modalities=['image', 'text'])
    msg = UserMessage(text=prompt)
    text, images = await chat.send_message_multimodal_response(msg)
    print(f'[{session}] text: {(text or "")[:120]}')
    if not images:
        print(f'[{session}] NO IMAGE RETURNED')
        return False
    data = base64.b64decode(images[0]['data'])
    with open(out_path, 'wb') as f:
        f.write(data)
    print(f'[{session}] saved {out_path} ({len(data)} bytes)')
    return True


async def main():
    tasks = [
        generate(
            prompt=(
                'Cinematic editorial travel photograph of Valle del Cocora in Colombia, late afternoon soft light. '
                'A solo traveler seen from behind stands centered-left, wearing a brown wide-brim hat and bright '
                'orange hiking jacket, looking up toward very tall wax palm trees (palma de cera). Lush green '
                'mountain ridge and misty Andes cliff in the background. Cloudy dramatic sky. Rich greens, warm '
                'orange accents on jacket, muted earth tones. Landscape orientation 16:9, sharp focus, high '
                'resolution, luxury travel magazine style. No text, no logo, no watermark, no border.'
            ),
            out_path='/app/frontend/public/hero-cocora-traveler.jpg',
            session='hero-cocora-slide1',
        ),
        generate(
            prompt=(
                'Panoramic editorial photograph of Bogotá, Colombia at golden hour. Wide elevated view of the '
                'city skyline with modern elegant architecture in the foreground and the lush green Cerros '
                'Orientales (eastern Andes mountains) rising behind. Monserrate chapel subtle on the ridge. '
                'Warm amber-gold light bathing the buildings, deep navy and teal shadows in the hills, pastel '
                'sky with soft clouds. Cinematic MICE luxury travel magazine style. Landscape 16:9, sharp, high '
                'resolution. No text, no logo, no watermark, no border, no people in frame.'
            ),
            out_path='/app/frontend/public/hero-bogota-panoramic.jpg',
            session='hero-bogota-slide3',
        ),
    ]
    results = await asyncio.gather(*tasks)
    print('Results:', results)


asyncio.run(main())
