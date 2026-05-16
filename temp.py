CHAR_SUBSTITUTIONS = {
    "A": "4",
    "E": "3",
    "S": "5",
    "I": "1"
}
from itertools import product

def expand_plates(plates: list[str]) -> list[str]:
    expanded = []
    for plate in plates:
        # Build options for each position: [original] or [original, substitution]
        options = []
        for char in plate:
            sub = CHAR_SUBSTITUTIONS.get(char)
            options.append([char, sub] if sub else [char])
        
        # product gives every combination across all positions
        for combo in product(*options):
            expanded.append("".join(combo))
    
    return expanded


# EASY
# 3ASY
# E4SY
# EA5Y
# 34SY
# 3A5Y
# E45Y
# 345Y
                

if __name__ == "__main__":
    plates = ["EASY", "PEASY"]
    plates = expand_plates(plates)
    print(plates)