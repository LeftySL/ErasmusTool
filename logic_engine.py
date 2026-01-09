import pandas as pd

class ErasmusLogic:
    def __init__(self):
        # 2026 Rules for Small Scale Partnerships (KA210)
        self.KA210_TIERS = {
            "Level A (€30,000)": 30000,
            "Level B (€60,000)": 60000
        }
        
        # 2026 Rules for Cooperation Partnerships (KA220)
        self.KA220_TIERS = {
            "Type 1 (€120,000)": 120000,
            "Type 2 (€250,000)": 250000,
            "Type 3 (€400,000)": 400000
        }

    def get_budget_target(self, action_type, tier_selection):
        # This was the missing function causing your error
        if action_type == "KA210 - Small Scale":
            return self.KA210_TIERS.get(tier_selection, 0)
        else:
            # Handle the case where tier_selection might be mismatched or None
            if not tier_selection:
                return 0
            return self.KA220_TIERS.get(tier_selection, 0)

    def validate_budget(self, target, current_activities):
        """
        Validates if the sum of activities matches the lump sum target.
        """
        current_total = sum([act['cost'] for act in current_activities])
        remaining = target - current_total
        
        if remaining == 0:
            return True, "✅ Perfect Match! Your budget is compliant.", 0
        elif remaining > 0:
            return False, f"⚠️ Under Budget. Add activities worth €{remaining:,}.", remaining
        else:
            return False, f"⛔ Over Budget! Cut activities worth €{abs(remaining):,}.", remaining

    def get_priorities(self):
        """Specific Environmental sub-priorities from the 2026 Guide"""
        return [
            "🌿 Promoting circular economy and biodiversity",
            "🚲 Promoting sustainable transport (Green Travel)",
            "🧠 Developing green skills and competences",
            "🏗️ Changing consumption habits and lifestyles"
        ]