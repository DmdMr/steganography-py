from PIL import Image
import secrets

BITS_FOR_LENGTH = 32

def text_to_bits(text: str) -> str:
    """
    Превращает текст в строку из 0 и 1.

    Пример:
    "A" -> UTF-8 байт 65 -> "01000001"
    """
    data = text.encode("utf-8")
    return "".join(format(byte, "08b") for byte in data)


def bits_to_text(bits: str) -> str:
    """
    Превращает строку из 0 и 1 обратно в текст.

    Пример:
    "01000001" -> 65 -> "A"
    """
    if len(bits) % 8 != 0:
        raise ValueError("Количество бит должно быть кратно 8.")

    data = bytearray()

    for i in range(0, len(bits), 8):
        byte_bits = bits[i:i + 8]
        data.append(int(byte_bits, 2))

    return data.decode("utf-8")


def embed_text(input_path: str, output_path: str, text: str) -> None:
    """
    Скрывает текст внутри изображения методом LSB.

    input_path — исходное изображение, например photo.png
    output_path — новое изображение, например secret.png
    text — текст, который нужно спрятать
    """
    image = Image.open(input_path).convert("RGB")
    pixels = list(image.getdata())

    message_bits = text_to_bits(text)

    text_length_in_bytes = len(text.encode("utf-8"))
    length_bits = format(text_length_in_bytes, f"0{BITS_FOR_LENGTH}b")

    all_bits = length_bits + message_bits

    capacity = len(pixels) * 3

    if len(all_bits) > capacity:
        raise ValueError(
            f"Текст слишком большой для этого изображения.\n"
            f"Нужно: {len(all_bits)} бит.\n"
            f"Доступно: {capacity} бит."
        )

    bit_index = 0
    new_pixels = []

    for r, g, b in pixels:
        channels = [r, g, b]

        for channel_index in range(3):
            if bit_index < len(all_bits):
                bit = int(all_bits[bit_index])
                channels[channel_index] = (channels[channel_index] & 0b11111110) | bit
                bit_index += 1

        new_pixels.append(tuple(channels))

    image.putdata(new_pixels)
    image.save(output_path, "PNG")

    print(f"Текст успешно скрыт. Результат сохранён: {output_path}")


def extract_text(stego_path: str) -> str:
    """
    Извлекает скрытый текст из изображения.
    """
    image = Image.open(stego_path).convert("RGB")
    pixels = list(image.getdata())

    length_bits = ""

    for r, g, b in pixels:
        length_bits += str(r & 1)
        length_bits += str(g & 1)
        length_bits += str(b & 1)

        if len(length_bits) >= BITS_FOR_LENGTH:
            break

    length_bits = length_bits[:BITS_FOR_LENGTH]
    text_length_in_bytes = int(length_bits, 2)

    needed_bits = BITS_FOR_LENGTH + text_length_in_bytes * 8
    capacity = len(pixels) * 3

    if needed_bits > capacity:
        raise ValueError("В изображении недостаточно данных для восстановления сообщения.")

    all_bits = ""

    for r, g, b in pixels:
        all_bits += str(r & 1)
        all_bits += str(g & 1)
        all_bits += str(b & 1)

        if len(all_bits) >= needed_bits:
            break

    all_bits = all_bits[:needed_bits]
    message_bits = all_bits[BITS_FOR_LENGTH:]

    return bits_to_text(message_bits)


def destroy_hidden_text(input_path: str, output_path: str) -> None:
    """
    Уничтожает скрытый текст, заменяя младшие биты
    RGB-каналов случайными значениями 0 или 1.
    """
    image = Image.open(input_path).convert("RGB")
    pixels = list(image.getdata())

    new_pixels = []

    for r, g, b in pixels:
        r = (r & 0b11111110) | secrets.randbits(1)
        g = (g & 0b11111110) | secrets.randbits(1)
        b = (b & 0b11111110) | secrets.randbits(1)

        new_pixels.append((r, g, b))

    image.putdata(new_pixels)
    image.save(output_path, "PNG")

    print(f"Скрытые данные уничтожены. Результат сохранён: {output_path}")


def show_hex_dump(file_path: str, number_of_bytes: int = 64) -> None:
    """
    Показывает первые байты файла в шестнадцатеричном виде.

    Это безопасный режим: файл только читается, но не изменяется.
    """
    with open(file_path, "rb") as file:
        data = file.read(number_of_bytes)

    print("\nПервые байты файла в hex:")

    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        hex_part = " ".join(format(byte, "02X") for byte in chunk)
        print(f"{i:08X}: {hex_part}")


def main():
    print("=" * 55)
    print("МИНИ-ПРОЕКТ: СТЕГАНОГРАФИЯ ТЕКСТА В ИЗОБРАЖЕНИИ")
    print("=" * 55)

    while True:
        print("\nВыберите действие:")
        print("1 — скрыть текст в изображении")
        print("2 — извлечь текст из изображения")
        print("3 — уничтожить скрытый текст")
        print("4 — показать hex-дамп изображения")
        print("0 — выйти")

        choice = input("\nВаш выбор: ").strip()

        if choice == "1":
            print("\n--- СКРЫТИЕ ТЕКСТА ---")

            input_image = input("Путь к исходному изображению: ").strip().strip("'\"")
            output_image = input("Путь для нового изображения: ").strip().strip("'\"")
            secret_text = input("Введите текст, который нужно скрыть: ")

            try:
                embed_text(input_image, output_image, secret_text)
            except FileNotFoundError:
                print("Ошибка: файл изображения не найден.")
            except ValueError as error:
                print(f"Ошибка: {error}")
            except Exception as error:
                print(f"Неожиданная ошибка: {error}")

        elif choice == "2":
            print("\n--- ИЗВЛЕЧЕНИЕ ТЕКСТА ---")

            stego_image = input("Путь к изображению со скрытым текстом: ").strip().strip("'\"")

            try:
                hidden_text = extract_text(stego_image)
                print("\nСкрытый текст:")
                print(hidden_text)
            except FileNotFoundError:
                print("Ошибка: файл изображения не найден.")
            except UnicodeDecodeError:
                print("Ошибка: скрытые данные повреждены или это не изображение с текстом.")
            except ValueError as error:
                print(f"Ошибка: {error}")
            except Exception as error:
                print(f"Неожиданная ошибка: {error}")

        elif choice == "3":
            print("\n--- УНИЧТОЖЕНИЕ СКРЫТОГО ТЕКСТА ---")

            input_image = input("Путь к изображению со скрытым текстом: ").strip().strip("'\"")
            output_image = input("Путь для очищенного изображения: ").strip().strip("'\"")

            try:
                destroy_hidden_text(input_image, output_image)
            except FileNotFoundError:
                print("Ошибка: файл изображения не найден.")
            except Exception as error:
                print(f"Неожиданная ошибка: {error}")

        elif choice == "4":
            print("\n--- HEX-ДАМП ИЗОБРАЖЕНИЯ ---")

            file_path = input("Путь к изображению: ").strip().strip("'\"")

            try:
                show_hex_dump(file_path)
            except FileNotFoundError:
                print("Ошибка: файл не найден.")
            except Exception as error:
                print(f"Неожиданная ошибка: {error}")

        elif choice == "0":
            print("Выход из программы.")
            break

        else:
            print("Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    main()