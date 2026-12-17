# Воспроизведение экспериментов

[Статья](../article.pdf) · [Данные](https://huggingface.co/datasets/Polozkova/synthetic-expiry-labels) · [Таблицы и предсказания](results/)

Выполняйте команды в Bash. Начните из корня репозитория. Программы находятся в scripts, манифесты и пилотные изображения в data, результаты в results.

Дальнейшие команды выполняются в research. Первая проверка использует только стандартную библиотеку Python 3.10, не скачивает веса и не меняет таблицы.

```sh
cd research
python3 scripts/verify_results.py
```

Для пересчёта всех правил, порога базового метода и парных интервалов достаточно NumPy 1.26.4. Для повторного распознавания установить все зависимости. Запускать в рабочей копии, так как run перезаписывает CSV и измерения времени.

```sh
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
bash run > repeat.txt
diff results/report.txt repeat.txt
```

## Изображения и модели

В data лежат 150 изображений предварительного опыта. В data/corpus находится манифест основного опыта. Если распакованный набор лежит в соседней с репозиторием папке huggingface, выполнить из research следующие команды.

```sh
python scripts/verify_results.py ../../huggingface
mkdir -p data/corpus/images
cp ../../huggingface/{development,validation,test}/*.jpg data/corpus/images/
mkdir -p data/layout/images
cp ../../huggingface/challenge/*.jpg data/layout/images/
python scripts/panels.py
python scripts/figures.py
python scripts/errors.py
```

Альтернатива для генерации с нуля — `python scripts/generate.py`. Требуются шрифты Arial, Arial Bold, Courier New Bold и Verdana из macOS. Запуск выполнен на macOS arm64, CPU, Python 3.10.11. При смене платформы или шрифтов растр и результаты могут отличаться. Для повторения измерений предпочтительны исходные JPEG. Скрипт hf.py формирует папку hf из data/corpus на одном томе.

Загрузка моделей из RapidAI/RapidOCR версии v3.10.0 на ModelScope проверяет SHA-256 по файлу hashes. Установленная библиотека RapidOCR имеет версию 3.10.1.

```sh
python scripts/fetch.py
python scripts/infer.py data 5 results/pilot5.jsonl
python scripts/infer.py data 6 results/pilot6.jsonl
python scripts/infer.py data/corpus 6 results/new.jsonl
python scripts/infer.py data/corpus 6 results/norm.jsonl 6000 norm
bash run
```

## Внешняя проверка

[ExpDate](https://felizang.github.io/expdate/index_dataset.html), A. C. Seker и S. C. Ahn, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), DOI 10.1016/j.eswa.2022.117310. Для проверки оставлены только числовые компоненты полных дат, объединённые слева направо. В комплект входят производные числовые строки и результаты распознавания. Фотографии скачиваются отдельно. Распаковать Date-Real.zip в real/Date-Real с annotations.json и images внутри.

```sh
python scripts/external.py
python scripts/infer.py real/Date-Real 6 results/real.jsonl
python scripts/external.py evaluate
python scripts/crop.py real/Date-Real 6 results/crop.jsonl
python scripts/evalcrop.py evaluate
```

В crop.jsonl рамка означает весь фрагмент. Опыт проверяет чтение цифр, выбор роли даты на реальных упаковках он не измеряет.

## Как читать результаты

В summary.csv поле file различает new (исходный вид), norm (бинаризация), pilot5 и pilot6. Поле split задаёт часть набора. Для итогового сравнения нужны test и subset=all. Столбцы recall, error, coverage, precision и specificity содержат доли. Пустое поле означает нулевой знаменатель. Время дано в секундах. post включает совместный расчёт правил из score.py без фильтра matched. Процессы выполнялись параллельно, замеры не предназначены для сравнения быстродействия.

В report.txt интервалы относятся к разности между context и указанным правилом. Первая строка каждой матрицы содержит нижние границы, вторая — верхние. Столбцы соответствуют полноте и частоте ошибочной выдачи в процентных пунктах. Уровень группировки — исходная маркировка.

## Дополнительные эксперименты

Вторая серия содержит 1200 изображений из 400 новых групп. В PROTOCOL.md зафиксировано сравнение. Для проверки контрольных сумм параметров выполнить из research команду shasum -a 256 -c protocol.sha256. Это локальные хеши, без внешнего заверения времени. Основной метод linked выбирает единственную различную дату с положительной связью. Формула context проверяется как вариант. На новом тесте метод linked дал 700 верных и 10 ошибочных ответов, очередь подписей дала 618 и 91. На 594 полных изображениях с числовой разметкой срока из Products-Real пространственное правило дало 77 верных дат, одну ошибку и 516 отказов. Эти оценки не следует объединять.

Чтобы пересчитать все дополнительные таблицы из сохранённых блоков, выполнить из research после установки NumPy следующие команды.

```sh
python scripts/additional.py > repeat-additional.txt
diff results/additional.txt repeat-additional.txt
python scripts/diagnose.py
python scripts/verify_results.py ../../huggingface
```

В additional.csv поле layout соответствует новому опыту, oracle — эталонным блокам по одной записи на каждую группу, new и norm — двум режимам первой серии, products — полным кадрам. В последнем случае multi означает наличие дополнительной метки date. Для previous выводится результат правила из рецензии, fifo соответствует очереди. В additional.txt интервалы получены с возвращением по 400 группам, 10 000 повторов, seed 42. Сравнение с очередью дополнительное.

Для повторного инференса развернуть изображения нового опыта, как указано выше, или выполнить `(cd data && python ../scripts/layouts.py)` на macOS. Веса загружает fetch.py. Внешние фотографии из [ExpDate](https://felizang.github.io/expdate/index_dataset.html) отдельно скачать из Products-Real.zip в real/Products-Real. Использован только каталог evaluation с annotations.json и images. Исходная коллекция A. C. Seker и S. C. Ahn доступна на [условиях CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Производные материалы включают преобразованные даты, признак другой даты и выходы OCR с маскированием постороннего текста. В архив проекта не входят внешние изображения и исходная разметка реальных упаковок.

```sh
python scripts/infer.py data/layout 6 results/layout.jsonl
python scripts/panels.py
python scripts/products.py real/Products-Real/evaluation
python scripts/infer.py real/Products-Real/evaluation 6 products_raw.jsonl
python scripts/minimize.py products_raw.jsonl
python scripts/additional.py
python scripts/diagnose.py
```

В products.jsonl сохранены координаты и распознанные маркеры и даты. Остальные символы после удаления пробелов заменены на #. minimize.py сверяет все решения до и после преобразования. Сырые строки не предназначены для публикации. products_meta.jsonl хранит результаты преобразования эталонных компонентов, включая null у 71 исключённого изображения. В products_diagnostic.csv отмечено присутствие верного значения до проверки контекста.

Для экспорта дополнительной серии в формат репозитория данных выполнить из research команду python scripts/export_layout.py hf после генерации изображений и запуска hf.py. В метаданных дополнительной серии материал flat означает однотонный фон, матрица единичная. Поле group имеет непересекающиеся диапазоны в двух сериях.

## Графики статьи

Из папки `research` выполните `python scripts/charts.py` после установки зависимостей. Скрипт использует Pillow и шрифт Arial или Liberation Sans. Для графика полноты по типам искажений он читает [summary.csv](results/summary.csv), для сравнения шести правил на дополнительном тесте — [additional.csv](results/additional.csv). Изображения сохраняются в [figures](../figures/). Повторное распознавание для построения графиков не требуется.
