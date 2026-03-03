import sys
import numpy as np
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit, QLabel

class SignalGUI(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sinyal Çizici")
        self.setGeometry(100, 100, 400, 300)
        self.initUI()
    
    def initUI(self):
        # Dikey düzen
        layout = QVBoxLayout()

        # 1. Soru
        # 1. Soru
        # 1. Soru

        self.inputs = []
        # 3 adet sinyal için genlik, frekans ve faz bilgilerini kullanıcıdan alıyoruz
        for i in range(1, 4):
            layout.addWidget(QLabel(f"{i}. Sinyal için Genlik, Frekans ve Faz:"))
            amp = QLineEdit(); amp.setPlaceholderText("Genlik")
            freq = QLineEdit(); freq.setPlaceholderText("Frekans")
            phase = QLineEdit(); phase.setPlaceholderText("Faz (derece cinsinden)")
            layout.addWidget(amp)
            layout.addWidget(freq)
            layout.addWidget(phase)
            self.inputs.append((amp, freq, phase))

        # Sinüs ve kosinüs sinyalleri çizdirme butonu. Buton self.plot_signals ile sinyalleri ciziyor
        btn = QPushButton("Sinyalleri Çiz")
        btn.clicked.connect(self.plot_signals)
        layout.addWidget(btn)

        #2. Soru
        #2. Soru
        #2. Soru

        # Fourier serisi girişleri
        layout.addWidget(QLabel("Fourier Serisi Girdileri:"))
        self.a0_input = QLineEdit(); self.a0_input.setPlaceholderText("a0")
        self.omega0_input = QLineEdit(); self.omega0_input.setPlaceholderText("omega0")
        self.T_input = QLineEdit(); self.T_input.setPlaceholderText("T")

        
        layout.addWidget(self.omega0_input)
        layout.addWidget(self.T_input)
        layout.addWidget(self.a0_input)

        self.ak_inputs = []
        for k in range(1, 4):
            ak = QLineEdit(); ak.setPlaceholderText(f"a{k}")
            layout.addWidget(ak)
            self.ak_inputs.append(ak)


        self.bk_inputs = []
        for k in range(1, 4):
            bk = QLineEdit(); bk.setPlaceholderText(f"b{k}")
            layout.addWidget(bk)
            self.bk_inputs.append(bk)            

        # Fourier serisini çizdirme butonu
        btn2 = QPushButton("Fourier Serisi Sinyali Çiz")
        btn2.clicked.connect(self.plot_fourier)
        layout.addWidget(btn2)


        self.setLayout(layout)

    #2.Soru icin girislerin islenmesi
    def plot_fourier(self):

        T = float(self.T_input.text())
        t = np.linspace(0, 5 * T, 5000)
        #daha uzun x araligi icin 5 i buyut
        
        omega0 = float(self.omega0_input.text())

        # Kullanıcıdan Fourier katsayıları alınır
        a0 = float(self.a0_input.text())
        ak = [float(edit.text()) for edit in self.ak_inputs]
        bk = [float(edit.text()) for edit in self.bk_inputs]

        # Fourier serisine göre sinyal hesaplanır
        signal = self.fourier_series_signal(t, a0, ak, bk, omega0)

        #Sinyali cizme
        plt.figure(figsize=(8, 4))
        plt.plot(t, signal, label="Fourier Serisi Sinyali")
        plt.legend()
        plt.grid()
        plt.title("Fourier Serisi ile Oluşturulan Sinyal")
        plt.xlabel("Zaman (t)")
        plt.ylabel("Genlik")
        plt.show()

    #2.soru icin sinyal(fourier serisinin hesaplanmasi)
    def fourier_series_signal(self, t, a0, ak, bk, omega0):

        #Fourier serisinin sabit terimi a0
        signal = a0 * np.ones_like(t)

        #Harmoniklerin her biri için sinüs ve kosinüs terimleri eklenmesi
        for k in range(1, 4):
            signal += ak[k - 1] * np.cos(k * omega0 * t) + bk[k - 1] * np.sin(k * omega0 * t)
        return signal


    #1. soru icin girislerin islenmesi
    def plot_signals(self):

        t = np.linspace(0, 5, 1000)
        #daha uzun x araligi icin

        # Tüm sinyallerin toplamı için başlangıç değeri
        total_signal = np.zeros_like(t)

        plt.figure(figsize=(10, 8))

        # Her sinyal için sinüs ve kosinüs bileşenleri çizilir
        for i, (amp_edit, freq_edit, phase_edit) in enumerate(self.inputs):
            A = float(amp_edit.text()) #genlik
            f = float(freq_edit.text()) #frekans
            theta = np.deg2rad(float(phase_edit.text())) #faz (dereceden radyana)

            sin_wave = A * np.sin(2 * np.pi * f * t + theta)
            cos_wave = A * np.cos(2 * np.pi * f * t + theta)

            total_signal += sin_wave + cos_wave

            plt.subplot(4, 1, i + 1)
            plt.plot(t, sin_wave, label=f"{i+1}. Sinüs")
            plt.plot(t, cos_wave, label=f"{i+1}. Kosinüs")
            plt.legend()
            plt.grid()

        # Toplam sinyal (sentez)
        plt.subplot(4, 1, 4)
        plt.plot(t, total_signal, label="Toplam Sinyal (Sentez)")
        plt.legend()
        plt.grid()

        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SignalGUI()
    gui.show()
    sys.exit(app.exec_())
