from exceptions.base import AppException


class DocumentNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            404,
            "Document not found"
        )