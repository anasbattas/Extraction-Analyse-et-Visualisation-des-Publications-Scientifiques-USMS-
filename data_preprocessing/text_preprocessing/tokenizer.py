import spacy
from spacy.lang.en import English
from spacy.tokenizer import Tokenizer as SpacyTokenizer

class ScientificTokenizer:
    def __init__(self):
        """Initialize tokenizer with scientific text handling"""
        self.nlp = English()
        self._customize_tokenizer()
        self.nlp.add_pipe('sentencizer')
    
    def _customize_tokenizer(self):
        """Add special rules for scientific text processing"""
        # Custom prefixes for scientific notation
        prefixes = self.nlp.Defaults.prefixes + [
            r'\[[A-Za-z]+\]',    # [PDF], [HTML]
            r'\([A-Za-z0-9]+\)',  # (Figure1), (pH)
            r'\d+\.\d+',          # Decimal numbers
            r'[A-Z]\.'            # Initials (A. Einstein)
        ]
        
        # Custom infixes for scientific terms
        infixes = self.nlp.Defaults.infixes + [
            r'(?<=[A-Za-z])-(?=[A-Za-z])'  # Hyphenated terms
        ]
        
        # Update the tokenizer
        self.nlp.tokenizer = SpacyTokenizer(
            self.nlp.vocab,
            prefix_search=spacy.util.compile_prefix_regex(prefixes).search,
            infix_finditer=spacy.util.compile_infix_regex(infixes).finditer
        )
    
    def tokenize(self, text: str) -> dict:
        """Tokenize text with sentence segmentation
        
        Args:
            text: Input text to tokenize
            
        Returns:
            Dictionary containing:
            - sentences: List of sentences with tokens
            - word_count: Total word count
        """
        doc = self.nlp(text)
        return {
            'sentences': [
                {
                    'text': sent.text,
                    'tokens': [token.text for token in sent]
                }
                for sent in doc.sents
            ],
            'word_count': len(doc)
        }