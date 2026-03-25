import random
import string

def generate_token(length=20, include_uppercase=True, include_lowercase=True, 
                     include_digits=True, include_symbols=True):
    """
    Generate a random token with specified criteria.
    
    Args:
        length (int): Length of the token (default: 20)
        include_uppercase (bool): Include uppercase letters
        include_lowercase (bool): Include lowercase letters
        include_digits (bool): Include digits
        include_symbols (bool): Include symbols
    
    Returns:
        str: Generated token
    """
    characters = ""
    
    if include_lowercase:
        characters += string.ascii_lowercase
    if include_uppercase:
        characters += string.ascii_uppercase
    if include_digits:
        characters += string.digits
    if include_symbols:
        characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    if not characters:
        raise ValueError("At least one character type must be included")
    
    token = ''.join(random.choice(characters) for _ in range(length))
    return token

def main():
    print("Random token Generator")
    print("-" * 25)
    
    try:
        length = int(input("Enter token length (default 20): ") or 20)
        
        print("\nCharacter types to include:")
        include_upper = input("Include uppercase letters? (Y/n): ").lower() != 'n'
        include_lower = input("Include lowercase letters? (Y/n): ").lower() != 'n'
        include_digits = input("Include digits? (Y/n): ").lower() != 'n'
        include_symbols = input("Include symbols? (Y/n): ").lower() != 'n'
        
        token = generate_token(
            length=length,
            include_uppercase=include_upper,
            include_lowercase=include_lower,
            include_digits=include_digits,
            include_symbols=include_symbols
        )
        
        print(f"\nGenerated token: {token}")
        
    except ValueError as e:
        print(f"Error: {e}")
    except KeyboardInterrupt:
        print("\nToken generation cancelled.")

if __name__ == "__main__":
    main()
