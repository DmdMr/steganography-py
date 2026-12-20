from cryptography.fernet import Fernet

# Ключ создаётся один раз и передаётся только доверенному человеку
key = Fernet.generate_key()
print("Секретный ключ:")
print(key.decode())

fernet = Fernet(key)

message = "Привет, это секретное сообщение"
encrypted_message = fernet.encrypt(message.encode())

print("Зашифрованное сообщение:")
print(encrypted_message.decode())

decrypted_message = fernet.decrypt(encrypted_message)

print("Расшифрованное сообщение:")
print(decrypted_message.decode())