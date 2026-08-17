import spacy

class ScientificLemmatizer:
    def __init__(self):
        self.nlp = spacy.load('en_core_web_sm', disable=['parser', 'ner'])
        self.custom_mapping = {
            "denoising": "denoise",
            "algorithms": "algorithm",
            "ph": "pH" 
        }
    
    def lemmatize(self, text):
        if not text:
            return []
            
        doc = self.nlp(text)
        lemmas = []
        for token in doc:
            lower_text = token.text.lower()
            if lower_text in self.custom_mapping:
                lemmas.append(self.custom_mapping[lower_text])
            elif token.text.isupper() or '-' in token.text:
                lemmas.append(token.text)  # Garder les acronymes et mots composés
            else:
                lemmas.append(token.lemma_)
        return lemmas


# Example usage:
if __name__ == "__main__":
    lemmatizer = ScientificLemmatizer()
    test_text = "new denoising model multi-frame super-resolution image reconstruction"
    lemmas = lemmatizer.lemmatize(test_text)
    print("Original text:", test_text)
    print("Lemmatized:", lemmas)
