"""Translation using OpenAI GPT-5 API."""

import logging
from typing import List, Dict, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)


class Translator:
    """Translate text using OpenAI GPT."""
    
    def __init__(self, api_key: str, api_base: Optional[str] = None):
        """Initialize translator.
        
        Args:
            api_key: OpenAI API key
            api_base: Optional custom API base URL
        """
        self.client = OpenAI(api_key=api_key, base_url=api_base)
    
    def translate_segments(
        self,
        segments: List[Dict],
        source_lang: str,
        target_lang: str
    ) -> List[Dict]:
        """Translate a list of text segments.
        
        Args:
            segments: List of segments with 'text', 'start', 'end' keys
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            List of segments with translated text
        """
        logger.info(f"Translating {len(segments)} segments from {source_lang} to {target_lang}")
        
        # Language name mapping for better prompts
        lang_names = {
            'en': 'English',
            'ja': 'Japanese',
            'zh': 'Chinese'
        }
        
        source_name = lang_names.get(source_lang, source_lang)
        target_name = lang_names.get(target_lang, target_lang)
        
        translated_segments = []
        
        # Batch translation for efficiency (process in chunks)
        batch_size = 10
        for i in range(0, len(segments), batch_size):
            batch = segments[i:i+batch_size]
            
            # Create batch prompt
            texts_to_translate = [seg['text'] for seg in batch]
            batch_text = '\n---\n'.join(texts_to_translate)
            
            prompt = f"""Translate the following {source_name} text to {target_name}.
Maintain natural speech patterns suitable for dubbing.
Keep the same number of segments separated by '---'.
Do not add explanations, only provide the translations.

{batch_text}"""
            
            try:
                response = self.client.chat.completions.create(
                    model="gpt-5",
                    messages=[
                        {
                            "role": "system",
                            "content": f"You are a professional translator specializing in {source_name} to {target_name} translation for video dubbing."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                
                translated_text = response.choices[0].message.content.strip()
                translations = translated_text.split('---')
                
                # Match translations with original segments
                for j, seg in enumerate(batch):
                    translation = translations[j].strip() if j < len(translations) else seg['text']
                    translated_segments.append({
                        'start': seg['start'],
                        'end': seg['end'],
                        'text': translation
                    })
                
                logger.info(f"Translated batch {i//batch_size + 1}/{(len(segments) + batch_size - 1)//batch_size}")
            
            except Exception as e:
                logger.error(f"Translation failed for batch: {e}")
                # Fallback: keep original text
                for seg in batch:
                    translated_segments.append(seg)
        
        logger.info(f"Translation complete: {len(translated_segments)} segments")
        return translated_segments
    
    def translate_simple(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate a single text string.
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            Translated text
        """
        lang_names = {
            'en': 'English',
            'ja': 'Japanese',
            'zh': 'Chinese'
        }
        
        source_name = lang_names.get(source_lang, source_lang)
        target_name = lang_names.get(target_lang, target_lang)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a professional translator from {source_name} to {target_name}."
                    },
                    {
                        "role": "user",
                        "content": f"Translate to {target_name}: {text}"
                    }
                ]
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise RuntimeError(f"Failed to translate text: {e}")
