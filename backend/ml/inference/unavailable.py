"""Stand-in when no model is installed. It never returns predictions."""


class UnavailableModel:
    ready = False

    def __init__(self, message: str):
        self.status_message = message

    def info(self) -> dict:
        return {"ready": False, "message": self.status_message}
