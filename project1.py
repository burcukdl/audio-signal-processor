import numpy as np
import matplotlib.pyplot as plt
import sounddevice as sd

# 1. MyConv Fonksiyonu 
def myConv(x, x_zero, y, y_zero):
    x = np.array(x, dtype=np.float32)
    y = np.array(y, dtype=np.float32)

    # Konvülasyon
    result = np.zeros(len(x) + len(y) - 1, dtype=np.float32)
    for n in range(len(result)):
        for k in range(len(x)):
            j = n - k # z[n] = ∑ x[k] * y[n - k] formülünün n-k kısmınının sağlanması
            if 0 <= j < len(y):
                result[n] += x[k] * y[j]

    # n=0 pozisyonunu hesapla
    result_zero = x_zero + y_zero
    return result, result_zero


# 2. Grafiksel ve Vektörel Karşılaştırma
def compare_convolution(x, n_idx, y, m_idx, x_zero, y_zero):
    my_result, result_zero = myConv(x, x_zero, y, y_zero)
    np_result = np.convolve(x, y)
    conv_indices = np.arange(-result_zero, -result_zero + len(my_result))

    print("x[n] =", x)
    print("x[n] indisleri =", n_idx)
    print("y[m] =", y)
    print("y[m] indisleri =", m_idx)
    print("MyConv Sonucu =", my_result)
    print("Hazir Conv Sonucu =", np_result)

    plt.figure(figsize=(10,6))

    plt.subplot(2,2,1)
    plt.stem(n_idx, x)
    plt.axvline(0, color='red', linestyle='--', label='n=0')
    plt.title('x[n]')
    plt.legend()

    plt.subplot(2,2,2)
    plt.stem(m_idx, y)
    plt.axvline(0, color='red', linestyle='--', label='n=0')
    plt.title('y[n]')
    plt.legend()

    plt.subplot(2,2,3)
    plt.stem(conv_indices, my_result)
    plt.axvline(0, color='red', linestyle='--', label='n=0')
    plt.title('MyConv(x[n]*y[m])')
    plt.legend()

    plt.subplot(2,2,4)
    plt.stem(conv_indices, np_result)
    plt.axvline(0, color='red', linestyle='--', label='n=0')
    plt.title('np.convolve(x, y)')
    plt.legend()

    plt.tight_layout()
    plt.show()

# 3. Ses Kaydı
def record_audio(duration):
    print(f"{duration} saniyelik kayıt başlıyor...")
    fs = 3000
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    print("Kayıt tamamlandı.")
    return audio.flatten(), fs

# 4. Sistem Uygulaması
def apply_system(x, A, M):

    # Giriş sinyalinin kopyası
    y = np.copy(x)

    # Giriş sinyaline, gecikmeli versiyonlarının ağırlıklı toplamı eklenir
    for k in range(1, M + 1):
        shift = 400 * k
        padded = np.concatenate((np.zeros(shift), x[:-shift])) if shift < len(x) else np.zeros(len(x))
        y += A * k * padded
    return y

# 5. Ses Çalma
def play_audio(x, fs):
    print("Ses çalıyor...")
    x = np.array(x, dtype=np.float32)
    sd.play(x, samplerate=fs)
    sd.wait()
    print("Ses bitti.")

# 6. Kullanıcıdan En Fazla 5 Farklı Sayı İçeren Veri Girişi Alma
def get_unique_input(prompt):
    while True:
        data = list(map(int, input(prompt).split()))
        
        # Eğer 5'ten fazla sayı varsa uyarı ver
        if len(set(data)) > 5:
            print("Veri setinizde en fazla 5 farklı sayı olmalıdır. Lütfen tekrar girin.")
        else:
            return data

# Main
if __name__ == "__main__":

    dataset_list = []
    for i in range(2):
        print(f"\n--- {i+1}. Veri Seti ---")

        x = get_unique_input("x[n] değerlerini boşlukla ayırarak girin: ")
        x_zero_value = int(input("x[n] içinde n=0'a karşılık gelen değeri girin: "))
        try:
            x_zero = x.index(x_zero_value)
        except ValueError:
            print("Hata: n=0 için verdiğiniz değer x[n] içinde bulunamadı.")
            continue

        y = get_unique_input("y[m] değerlerini boşlukla ayırarak girin: ")
        y_zero_value = int(input("y[m] içinde n=0'a karşılık gelen değeri girin: "))
        try:
            y_zero = y.index(y_zero_value)
        except ValueError:
            print("Hata: n=0 için verdiğiniz değer y[m] içinde bulunamadı.")
            continue

        dataset_list.append({
            "x": x,
            "x_zero": x_zero,
            "y": y,
            "y_zero": y_zero
        })

    for i, data in enumerate(dataset_list):
        print(f"\n=== {i+1}. Veri Seti Karşılaştırması ===")
        x = np.array(data["x"])
        y = np.array(data["y"])

        n_idx = list(range(-data["x_zero"], len(x) - data["x_zero"]))
        m_idx = list(range(-data["y_zero"], len(y) - data["y_zero"]))

        compare_convolution(x, n_idx, y, m_idx, data["x_zero"], data["y_zero"])


    # Ses kayıtları
    X1, fs1 = record_audio(5)
    X2, fs2 = record_audio(10)

    # Sistem uygulanması
    A = 0.5
    for X, name, fs in zip([X1, X2], ['SES1', 'SES2'], [fs1, fs2]):
        for M in [3, 4, 5]:
            print(f"\n{name} için M = {M}")

            # Sistemi uygula
            filtered = apply_system(X, A, M)

            # Uygulanan sistemin dürtü cevabını (impulse response) oluştur
            impulse_response = np.zeros(400*M + 1)
            impulse_response[0] = 1
            for k in range(1, M + 1):
                impulse_response[400 * k] = A * k

            # Giriş sinyali ile dürtü cevabını konvülasyon
            myY, _ = myConv(X, 0, impulse_response, 0)
            Y = np.convolve(X, impulse_response)

            print(f"myConv ile filtrelenmiş {name}, M={M} sonucu: Ses çalınıyor...")
            play_audio(myY, fs)
            print(f"np.convolve ile filtrelenmiş {name}, M={M} sonucu: Ses çalınıyor...")
            play_audio(Y, fs)

    print("\nTüm işlemler tamamlandı.")
