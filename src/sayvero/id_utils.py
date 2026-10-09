import secrets

from sayvero.constants import ID_ALPHABET, ID_LENGTH


class IdUtils:
    @staticmethod
    def generate_id() -> str:
        characters = []
        for _ in range(ID_LENGTH):
            characters.append(secrets.choice(ID_ALPHABET))
        return "".join(characters)
