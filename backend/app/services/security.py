import re
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import IPRule, SensitiveWord
import ahocorasick

class SecurityService:
    def __init__(self):
        self.ip_whitelist = set()
        self.ip_blacklist = set()
        self.sensitive_words_regex = [] # List of compiled regex patterns
        self.automaton = ahocorasick.Automaton()
        self.has_automaton = False

    async def load_rules(self, db: AsyncSession):
        # Load IP rules
        ip_res = await db.execute(select(IPRule))
        ip_rules = ip_res.scalars().all()
        
        self.ip_whitelist = {r.ip for r in ip_rules if r.type == 'allow'}
        self.ip_blacklist = {r.ip for r in ip_rules if r.type == 'block'}

        # Load Sensitive Words
        word_res = await db.execute(select(SensitiveWord))
        words = word_res.scalars().all()
        
        self.sensitive_words_regex = []
        self.automaton = ahocorasick.Automaton()
        automaton_count = 0
        
        for w in words:
            try:
                if not w.word:
                    continue
                    
                if w.is_regex:
                    pattern = re.compile(w.word, re.IGNORECASE)
                    self.sensitive_words_regex.append(pattern)
                    print(f"Loaded sensitive regex: {w.word}")
                else:
                    # Add to AC automaton for fast string matching
                    # Use lower case for case-insensitive matching (we'll lower the input text)
                    if w.word.strip():
                        self.automaton.add_word(w.word.lower(), w.word)
                        automaton_count += 1
            except re.error:
                print(f"Invalid regex for sensitive word: {w.word}")
        
        if automaton_count > 0:
            self.automaton.make_automaton()
            self.has_automaton = True
        else:
            self.has_automaton = False
            
        print(f"Total regex rules: {len(self.sensitive_words_regex)}")
        print(f"Total literal words in AC automaton: {automaton_count}")

    def check_ip(self, ip: str) -> bool:
        """
        Returns True if allowed, False if blocked.
        Logic: 
        1. If whitelist exists, IP MUST be in whitelist (unless empty).
        2. If blacklist exists, IP MUST NOT be in blacklist.
        """
        # If whitelist is active (not empty), deny if not in it
        if self.ip_whitelist and ip not in self.ip_whitelist:
            return False
            
        # Check blacklist
        if ip in self.ip_blacklist:
            return False
            
        return True

    def check_sensitive_content(self, text: str) -> bool:
        """
        Returns True if content contains sensitive words (BLOCKED), False otherwise.
        """
        if not text:
            return False
            
        # 1. AC Automaton Check (Fast literal match)
        if self.has_automaton:
            text_lower = text.lower()
            # iter() returns (end_index, value) tuple
            for _, original_word in self.automaton.iter(text_lower):
                print(f"Blocked content due to literal match: {original_word}")
                return True
            
        # 2. Regex Check (Slower, complex patterns)
        for pattern in self.sensitive_words_regex:
            if pattern.search(text):
                print(f"Blocked content due to regex match: {pattern.pattern}")
                return True
                
        return False

security_service = SecurityService()
