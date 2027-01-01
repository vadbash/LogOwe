from enum import Enum


class CurrencyCode(str, Enum):
    USD = "USD"
    EUR = "EUR"
    PLN = "PLN"
    UAH = "UAH"
