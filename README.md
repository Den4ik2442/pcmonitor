# PC Monitor

Локальная панель мониторинга компьютера для Windows: загрузка процессора, видеокарты и памяти,
температуры, вентиляторы, здоровье дисков, процессы, соединения, автозагрузка и сведения о железе.
Панель открывается в браузере по адресу http://127.0.0.1:8777, программа живёт в трее.

## Скачать

Готовый файл PCMonitor.exe лежит на странице [Releases](https://github.com/Den4ik2442/pcmonitor/releases).
Контрольная сумма — в SHA256SUMS.txt рядом с ним. Программу нужно запускать от имени администратора,
иначе Windows не отдаёт температуры процессора.

## Запуск из исходников

    pip install psutil pystray pillow
    python pc_monitor.py

Температуры на Windows читает библиотека LibreHardwareMonitor (lib\LibreHardwareMonitorLib.dll).
Её скачивает build_exe.bat.

## Сборка exe

Запустите build_exe.bat — получится dist\PCMonitor.exe. Тесты: run_tests.bat.

Автор: Den4ik2442
