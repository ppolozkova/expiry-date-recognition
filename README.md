# Распознавание срока годности по изображению маркировки

Полозкова Полина Александровна, НИТУ «МИСиС», Москва, Россия.

[Рукопись](article.pdf) · [LaTeX](article.tex) · [Сводные результаты](research/summary.csv) · [Парные интервалы](research/report.txt)

Входом служит фрагмент маркировки с латинскими подписями. Выходом служит дата в формате ISO или отказ. Вывод о пригодности продукта не делается.

![Выделенные текстовые области](boxes.jpg)

На 1200 отложенных синтетических изображениях PP-OCRv6 tiny и контекстное правило без бинаризации дали 529 правильных дат и 6 неверных. Из 720 положительных случаев 185 остались без ответа. На 480 отрицательных и неоднозначных примерах не выдано ни одной даты. Для точечной печати получено лишь 10 верных ответов из 180 положительных. На этом наборе простое сопоставление с положительной подписью воспроизводит все решения взвешенной формулы.

## Проверка

Из корня репозитория запустить `tectonic article.tex`. Класс и LICENSE взяты из [шаблона МИСИС](https://github.com/sadekovlar/misis-article-latex/tree/7b16e2c99fc8e0eab64be02f10fd2077c956dc6f). Лицензия шаблона относится к его компонентам. Сборка проверена с Tectonic 0.17.0.

Дальнейшие команды выполняются в research. Первая проверка использует только стандартную библиотеку Python 3.10, не скачивает веса и не меняет таблицы.

```sh
cd research
python3 verify_results.py
```

Для пересчёта всех правил, порога базового метода и парных интервалов достаточно NumPy 1.26.4. Для повторного распознавания установить все зависимости. Запускать в рабочей копии, так как run перезаписывает CSV и измерения времени.

```sh
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
bash run > repeat.txt
diff report.txt repeat.txt
```

## Изображения и модели

В data лежат 150 изображений предварительного опыта. В corpus находится манифест основного опыта. Если распакованный набор лежит в соседней с репозиторием папке huggingface, выполнить из research следующие команды.

```sh
python verify_results.py ../../huggingface
mkdir -p corpus/images
cp ../../huggingface/{development,validation,test}/*.jpg corpus/images/
mkdir -p layout/images
cp ../../huggingface/challenge/*.jpg layout/images/
python panels.py
python figures.py
python errors.py
```

Альтернатива для генерации с нуля — `python generate.py`. Требуются шрифты Arial, Arial Bold, Courier New Bold и Verdana из macOS. Запуск выполнен на macOS arm64, CPU, Python 3.10.11. При смене платформы или шрифтов растр и результаты могут отличаться. Для повторения измерений предпочтительны исходные JPEG. Скрипт hf.py формирует папку hf из corpus на одном томе.

Загрузка моделей из RapidAI/RapidOCR версии v3.10.0 на ModelScope проверяет SHA-256 по файлу hashes. Установленная библиотека RapidOCR имеет версию 3.10.1.

```sh
python fetch.py
python infer.py data 5 pilot5.jsonl
python infer.py data 6 pilot6.jsonl
python infer.py corpus 6 new.jsonl
python infer.py corpus 6 norm.jsonl 6000 norm
bash run
```

## Внешняя проверка

[ExpDate](https://felizang.github.io/expdate/index_dataset.html), A. C. Seker и S. C. Ahn, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), DOI 10.1016/j.eswa.2022.117310. Для проверки оставлены только числовые компоненты полных дат, объединённые слева направо. В комплект входят производные числовые строки и результаты распознавания. Фотографии скачиваются отдельно. Распаковать Date-Real.zip в real/Date-Real с annotations.json и images внутри.

```sh
python external.py
python infer.py real/Date-Real 6 real.jsonl
python external.py evaluate
python crop.py real/Date-Real 6 crop.jsonl
python evalcrop.py evaluate
```

В crop.jsonl рамка означает весь фрагмент. Опыт проверяет чтение цифр, выбор роли даты на реальных упаковках он не измеряет.

## Как читать результаты

В summary.csv поле file различает new (исходный вид), norm (бинаризация), pilot5 и pilot6. Поле split задаёт часть набора. Для итогового сравнения нужны test и subset=all. Столбцы recall, error, coverage, precision и specificity содержат доли. Пустое поле означает нулевой знаменатель. Время дано в секундах. post включает совместный расчёт правил из score.py без фильтра matched. Процессы выполнялись параллельно, замеры не предназначены для сравнения быстродействия.

В report.txt интервалы относятся к разности между context и указанным правилом. Первая строка каждой матрицы содержит нижние границы, вторая — верхние. Столбцы соответствуют полноте и частоте ошибочной выдачи в процентных пунктах. Уровень группировки — исходная маркировка.

## Дополнительные эксперименты

Вторая серия содержит 1200 изображений из 400 новых групп. В PROTOCOL.md зафиксировано сравнение. Для проверки контрольных сумм параметров выполнить из research команду shasum -a 256 -c protocol.sha256. Это локальные хеши, без внешнего заверения времени. Основной метод linked выбирает единственную различную дату с положительной связью. Формула context проверяется как вариант. На новом тесте метод linked дал 700 верных и 10 ошибочных ответов, очередь подписей дала 618 и 91. На 594 полных изображениях с числовой разметкой срока из Products-Real пространственное правило дало 77 верных дат, одну ошибку и 516 отказов. Эти оценки не следует объединять.

Чтобы пересчитать все дополнительные таблицы из сохранённых блоков, выполнить из research после установки NumPy следующие команды.

```sh
python additional.py > repeat-additional.txt
diff additional.txt repeat-additional.txt
python diagnose.py
python verify_results.py ../../huggingface
```

В additional.csv поле layout соответствует новому опыту, oracle — эталонным блокам по одной записи на каждую группу, new и norm — двум режимам первой серии, products — полным кадрам. В последнем случае multi означает наличие дополнительной метки date. Для previous выводится результат правила из рецензии, fifo соответствует очереди. В additional.txt интервалы получены с возвращением по 400 группам, 10 000 повторов, seed 42. Сравнение с очередью дополнительное.

Для повторного инференса развернуть изображения нового опыта, как указано выше, или выполнить python layouts.py на macOS. Веса загружает fetch.py. Внешние фотографии из [ExpDate](https://felizang.github.io/expdate/index_dataset.html) отдельно скачать из Products-Real.zip в real/Products-Real. Использован только каталог evaluation с annotations.json и images. Исходная коллекция A. C. Seker и S. C. Ahn доступна на [условиях CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Производные материалы включают преобразованные даты, признак другой даты и выходы OCR с маскированием постороннего текста. В архив проекта не входят внешние изображения и исходная разметка реальных упаковок.

```sh
python infer.py layout 6 layout.jsonl
python panels.py
python products.py real/Products-Real/evaluation
python infer.py real/Products-Real/evaluation 6 products_raw.jsonl
python minimize.py products_raw.jsonl
python additional.py
python diagnose.py
```

В products.jsonl сохранены координаты и распознанные маркеры и даты. Остальные символы после удаления пробелов заменены на #. minimize.py сверяет все решения до и после преобразования. Сырые строки не предназначены для публикации. products_meta.jsonl хранит результаты преобразования эталонных компонентов, включая null у 71 исключённого изображения. В products_diagnostic.csv отмечено присутствие верного значения до проверки контекста.

Для экспорта дополнительной серии в формат репозитория данных выполнить из research команду python export_layout.py hf после генерации изображений и запуска hf.py. В метаданных дополнительной серии материал flat означает однотонный фон, матрица единичная. Поле group имеет непересекающиеся диапазоны в двух сериях.


[Синтетический набор данных](https://huggingface.co/datasets/Polozkova/synthetic-expiry-labels)
