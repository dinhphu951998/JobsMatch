import pandas as pd
import numpy as np
import re
from collections import OrderedDict
import string

class Utils:
    
    def __init__(self,
                 tech_path='tech_stack/technology_normalized.csv',
                 action_words_path='soft_skills/action_words_enriched.csv',
                 soft_skills_mapping_path='soft_skills/action_word_to_soft_skill_mapping.csv'):
        self._load_data(tech_path, action_words_path, soft_skills_mapping_path)
        self._compile_patterns()


    def _load_data(self, tech_path, action_words_path, soft_skills_mapping_path):
        # Tech stack data
        technology_df = pd.read_csv(tech_path)
        self.all_technologies = technology_df.name.tolist()

        # Soft skills data
        action_words_df = pd.read_csv(action_words_path)
        soft_skills_mapping_df = pd.read_csv(soft_skills_mapping_path)

        # Create an ordered dictionary of action words to preserve priority
        self.action_words_dict = dict(zip(np.concatenate([action_words_df['base'],
                                        action_words_df['past'].values,
                                        action_words_df['plural'].values,
                                        action_words_df['gerund'].values]), action_words_df['base']))

        self.soft_skills_dict = dict(zip(soft_skills_mapping_df['action_word'], soft_skills_mapping_df['soft_skill']))


    def _compile_patterns(self):
        self.sentence_pattern = re.compile(r'[\n\.!?]+')

        tech_pattern_str = r'\b(' + '|'.join(map(re.escape, self.all_technologies)) + r')\b'
        self.tech_pattern = re.compile(tech_pattern_str, re.IGNORECASE)

        action_words_pattern_str = r'\b(' + '|'.join(re.escape(word) for word in self.action_words_dict.keys()) + r')\b'
        self.action_words_pattern = re.compile(action_words_pattern_str, re.IGNORECASE)


    def extract_tech_stacks(self, description: str) -> str:
        if not isinstance(description, str) or not self.tech_pattern:
            return ""

        tech_stacks = set(self.tech_pattern.findall(description.lower()))
        return ".".join(sorted(list(tech_stacks)))


    def extract_soft_skills(self, description: str) -> str:
        if not isinstance(description, str) or not self.action_words_pattern:
            return ""

        sentences = self.sentence_pattern.split(description)
        found_soft_skills = set()

        for sentence in sentences:
            sentence_lower = sentence.lower().strip()
            if not sentence_lower:
                continue

            match = self.action_words_pattern.search(sentence_lower)
            if match:
                action_word = match.group(1)
                category = self.action_words_dict.get(action_word)
                if category:
                    soft_skill = self.soft_skills_dict.get(category)
                    if soft_skill:
                        found_soft_skills.add(soft_skill)

        return ".".join(sorted(list(found_soft_skills)))


    def remove_punctuation(self, text):
        # '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'
        new_text = ''.join(' ' if char in string.punctuation else char for char in text)
        new_text = ' '.join(new_text.split())
        return new_text
