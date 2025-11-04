"""Утилиты для работы с числами и текстом"""


def number_to_words_ru(number: float, unit: str = "") -> str:
    """
    Конвертирует число в строку прописью на русском языке
    
    Args:
        number: Число для конвертации
        unit: Единица измерения ('rub' для рублей, 'kg' для килограмм)
    
    Returns:
        Строка с числом прописью
    """
    # Словари для конвертации
    ones = ["", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
    ones_female = ["", "одна", "две", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
    tens_special = ["десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать", 
                    "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать"]
    tens = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто"]
    hundreds = ["", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот"]
    
    def declension(number: int, forms: list) -> str:
        """Склонение существительных (forms: [рубль, рубля, рублей])"""
        n = abs(number) % 100
        n1 = n % 10
        if 10 < n < 20:
            return forms[2]
        if n1 == 1:
            return forms[0]
        if 2 <= n1 <= 4:
            return forms[1]
        return forms[2]
    
    def convert_group(n: int, female: bool = False) -> str:
        """Конвертирует группу из 3 цифр в слова"""
        result = []
        h = n // 100
        t = (n % 100) // 10
        o = n % 10
        
        if h > 0:
            result.append(hundreds[h])
        
        if t == 1:
            result.append(tens_special[o])
        else:
            if t > 0:
                result.append(tens[t])
            if o > 0:
                result.append(ones_female[o] if female else ones[o])
        
        return " ".join(result)
    
    # Разделяем целую и дробную части
    integer_part = int(number)
    fractional_part = round((number - integer_part) * 100)
    
    if integer_part == 0:
        result = "ноль"
    else:
        # Разбиваем число на группы (миллиарды, миллионы, тысячи, единицы)
        groups = []
        temp = integer_part
        
        # Единицы
        groups.append(temp % 1000)
        temp //= 1000
        
        # Тысячи
        groups.append(temp % 1000)
        temp //= 1000
        
        # Миллионы
        groups.append(temp % 1000)
        temp //= 1000
        
        # Миллиарды
        groups.append(temp % 1000)
        
        result_parts = []
        
        # Миллиарды
        if groups[3] > 0:
            result_parts.append(convert_group(groups[3]))
            result_parts.append(declension(groups[3], ["миллиард", "миллиарда", "миллиардов"]))
        
        # Миллионы
        if groups[2] > 0:
            result_parts.append(convert_group(groups[2]))
            result_parts.append(declension(groups[2], ["миллион", "миллиона", "миллионов"]))
        
        # Тысячи (женский род)
        if groups[1] > 0:
            result_parts.append(convert_group(groups[1], female=True))
            result_parts.append(declension(groups[1], ["тысяча", "тысячи", "тысяч"]))
        
        # Единицы
        if groups[0] > 0 or not result_parts:
            result_parts.append(convert_group(groups[0]))
        
        result = " ".join(result_parts).strip()
    
    # Добавляем единицы измерения
    if unit == "rub":
        rub_word = declension(integer_part, ["рубль", "рубля", "рублей"])
        kop_word = declension(fractional_part, ["копейка", "копейки", "копеек"])
        return f"{result} {rub_word} {fractional_part:02d} {kop_word}"
    elif unit == "kg":
        kg_word = declension(integer_part, ["килограмм", "килограмма", "килограмм"])
        return f"{result} {kg_word}"
    else:
        return result


def weight_to_words(weight: float) -> str:
    """Конвертирует вес в килограммах в текст прописью"""
    return number_to_words_ru(weight, unit="kg")


def money_to_words(amount: float) -> str:
    """Конвертирует сумму в рублях в текст прописью"""
    return number_to_words_ru(amount, unit="rub")


