import re
from pathlib import Path

class TextCleaner:
    def __init__(self, language: str = 'english'):
        """
        Initialize text cleaner with language-specific stopwords.
        
        Args:
            language: Language for stopwords ('english', 'french', 'arabic', etc.).
        """
        self.stopwords = self._load_stopwords(language)
    
    def _load_stopwords(self, language: str) -> set:
        """
        Load stopwords from a file.
        
        Args:
            language: Language identifier.
            
        Returns:
            Set of stopwords.
        """
        # Construct the path to the stopwords file
        path = Path(__file__).parent / 'stopwords' / f'{language}.txt'
        with open(path, 'r', encoding='utf-8') as f:
            return set(line.strip() for line in f if line.strip())
    
    def clean(self, text: str) -> str:
        """
        Clean and normalize text:
         - Remove all special characters (keeping only alphanumerics and whitespace)
         - Remove stopwords
         - Normalize whitespace
        
        Args:
            text: Input text to clean.
            
        Returns:
            Cleaned text.
        """
        if not text:
            return ""
        
        # Remove all special characters: keep only letters, digits and whitespace.
        text = re.sub(r'[^A-Za-z0-9\s]', ' ', text)
        
        # Normalize whitespace (convert multiple spaces/newlines into a single space)
        text = re.sub(r'\s+', ' ', text)
        
        # Remove stopwords from the cleaned text
        words = [w for w in text.split() if w.lower() not in self.stopwords]
        return ' '.join(words).strip()
