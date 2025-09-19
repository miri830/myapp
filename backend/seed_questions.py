import asyncio
import sys
import os
sys.path.append('/app/backend')

from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

questions_data = [
    # Python Sintaksisi
    {
        "category": "python_syntax",
        "question_text": "Python-da dəyişən adları necə yazılmalıdır?",
        "option_a": "CamelCase formatında",
        "option_b": "snake_case formatında", 
        "option_c": "kebab-case formatında",
        "option_d": "UPPERCASE formatında",
        "correct_answer": "B",
        "explanation": "Python-da dəyişən adları snake_case formatında yazılır (məsələn: my_variable)"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da kommentariya başlamaq üçün hansı simvoldan istifadə olunur?",
        "option_a": "//",
        "option_b": "/*",
        "option_c": "#",
        "option_d": "--",
        "correct_answer": "C",
        "explanation": "Python-da tək sətirik kommentariyalar # simvolu ilə başlayır"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da hansı açar söz döngüləri məcburi dayandırmaq üçün istifadə olunur?",
        "option_a": "stop",
        "option_b": "break",
        "option_c": "exit",
        "option_d": "end",
        "correct_answer": "B",
        "explanation": "break açar sözü döngüləri məcburi dayandırmaq üçün istifadə olunur"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da hansı simvol ilə kod blokları müəyyən edilir?",
        "option_a": "{ }",
        "option_b": "( )",
        "option_c": "Indentation (girinti)",
        "option_d": "[ ]",
        "correct_answer": "C",
        "explanation": "Python-da kod blokları indentation (girinti) ilə müəyyən edilir"
    },
    {
        "category": "python_syntax",
        "question_text": "Aşağıdakılardan hansı Python-da düzgün string yaratma üsuludur?",
        "option_a": "'Salam dünya'",
        "option_b": "\"Salam dünya\"",
        "option_c": "'''Salam dünya'''",
        "option_d": "Hamısı düzgündür",
        "correct_answer": "D",
        "explanation": "Python-da string yaratmaq üçün tək, cüt və ya üçlü dırnaq işarələrindən istifadə etmək olar"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da hansı açar söz şərti operatorun ikinci hissəsini göstərir?",
        "option_a": "otherwise",
        "option_b": "else",
        "option_c": "then",
        "option_d": "default",
        "correct_answer": "B",
        "explanation": "else açar sözü if şərtinin yanlış olduğu halda icra ediləcək kodu göstərir"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da funksiya necə təyin edilir?",
        "option_a": "function myFunc():",
        "option_b": "def myFunc():",
        "option_c": "func myFunc():",
        "option_d": "define myFunc():",
        "correct_answer": "B",
        "explanation": "Python-da funksiyalar def açar sözü ilə təyin edilir"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da hansı operator tam bölmə əməliyyatını yerinə yetirir?",
        "option_a": "/",
        "option_b": "//",
        "option_c": "%",
        "option_d": "**",
        "correct_answer": "B",
        "explanation": "// operatoru tam bölmə əməliyyatını yerinə yetirir və nəticəni tam ədəd olaraq verir"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da lambda funksiya nədir?",
        "option_a": "Böyük funksiya",
        "option_b": "Anonim funksiya",
        "option_c": "Xarici funksiya",
        "option_d": "Sistem funksiyası",
        "correct_answer": "B",
        "explanation": "Lambda funksiyalar kiçik, anonim funksiyalardır və bir sətirdə yazıla bilər"
    },
    {
        "category": "python_syntax",
        "question_text": "Python-da range(1, 10, 2) nəticəsi nədir?",
        "option_a": "[1, 3, 5, 7, 9]",
        "option_b": "[1, 2, 3, 4, 5, 6, 7, 8, 9]",
        "option_c": "[2, 4, 6, 8, 10]",
        "option_d": "[1, 3, 5, 7]",
        "correct_answer": "A",
        "explanation": "range(1, 10, 2) 1-dən başlayıb 10-a qədər (daxil edilməyən) 2 addımla gedir: 1, 3, 5, 7, 9"
    },

    # Alqoritmlər
    {
        "category": "algorithms",
        "question_text": "Bubble Sort alqoritminin ən pis halda vaxt mürəkkəbliyi nədir?",
        "option_a": "O(n)",
        "option_b": "O(n log n)",
        "option_c": "O(n²)",
        "option_d": "O(n³)",
        "correct_answer": "C",
        "explanation": "Bubble Sort-un ən pis halda vaxt mürəkkəbliyi O(n²)-dir"
    },
    {
        "category": "algorithms",
        "question_text": "Binary Search alqoritmi üçün məlumatlar necə olmalıdır?",
        "option_a": "Sıralanmış",
        "option_b": "Sıralanmamış",
        "option_c": "Təkrarlanmayan",
        "option_d": "Fərqi yoxdur",
        "correct_answer": "A",
        "explanation": "Binary Search yalnız sıralanmış məlumatlar üzərində işləyir"
    },
    {
        "category": "algorithms",
        "question_text": "Rekursiya nədir?",
        "option_a": "Funksiyaların bir-birini çağırması",
        "option_b": "Funksiyanın öz-özünü çağırması",
        "option_c": "Döngü yaratmaq",
        "option_d": "Məlumat strukturu",
        "correct_answer": "B",
        "explanation": "Rekursiya funksiyanın öz-özünü çağırması prosesidir"
    },
    {
        "category": "algorithms",
        "question_text": "Fibonacci ardıcıllığında növbəti ədəd necə tapılır?",
        "option_a": "Əvvəlki ədədin 2 mislə vurulması",
        "option_b": "Əvvəlki iki ədədin toplanması",
        "option_c": "Əvvəlki ədədə 1 əlavə edilməsi",
        "option_d": "Əvvəlki ədədin kvadratı",
        "correct_answer": "B",
        "explanation": "Fibonacci ardıcıllığında hər ədəd əvvəlki iki ədədin cəmidir"
    },
    {
        "category": "algorithms",
        "question_text": "Linear Search alqoritminin vaxt mürəkkəbliyi nədir?",
        "option_a": "O(1)",
        "option_b": "O(log n)",
        "option_c": "O(n)",
        "option_d": "O(n²)",
        "correct_answer": "C",
        "explanation": "Linear Search bütün elementləri ardıcıl yoxladığı üçün vaxt mürəkkəbliyi O(n)-dir"
    },
    {
        "category": "algorithms",
        "question_text": "Merge Sort alqoritminin strategiyası nədir?",
        "option_a": "Böl və idarə et",
        "option_b": "Açgözlü alqoritm",
        "option_c": "Dinamik proqramlaşdırma",
        "option_d": "Backtracking",
        "correct_answer": "A",
        "explanation": "Merge Sort 'böl və idarə et' strategiyasından istifadə edir"
    },
    {
        "category": "algorithms",
        "question_text": "Big O notasiyası nəyi ölçür?",
        "option_a": "Yaddaş istifadəsi",
        "option_b": "Kod uzunluğu",
        "option_c": "Alqoritmin səmərəliliyini",
        "option_d": "Proqramçı sayı",
        "correct_answer": "C",
        "explanation": "Big O notasiyası alqoritmin vaxt və ya yer mürəkkəbliyini, yəni səmərəliliyini ölçür"
    },
    {
        "category": "algorithms",
        "question_text": "Quick Sort alqoritminin orta halda vaxt mürəkkəbliyi nədir?",
        "option_a": "O(n)",
        "option_b": "O(n log n)",
        "option_c": "O(n²)",
        "option_d": "O(log n)",
        "correct_answer": "B",
        "explanation": "Quick Sort-un orta halda vaxt mürəkkəbliyi O(n log n)-dir"
    },
    {
        "category": "algorithms",
        "question_text": "DFS (Depth-First Search) hansı məlumat strukturundan istifadə edir?",
        "option_a": "Queue",
        "option_b": "Stack",
        "option_c": "Array",
        "option_d": "Hash Table",
        "correct_answer": "B",
        "explanation": "DFS alqoritmi Stack məlumat strukturundan istifadə edir"
    },
    {
        "category": "algorithms",
        "question_text": "BFS (Breadth-First Search) hansı məlumat strukturundan istifadə edir?",
        "option_a": "Stack",
        "option_b": "Queue",
        "option_c": "Array",
        "option_d": "Linked List",
        "correct_answer": "B",
        "explanation": "BFS alqoritmi Queue məlumat strukturundan istifadə edir"
    },

    # OOP (Object-Oriented Programming)
    {
        "category": "oop",
        "question_text": "Python-da klass necə təyin edilir?",
        "option_a": "class MyClass:",
        "option_b": "Class MyClass:",
        "option_c": "define class MyClass:",
        "option_d": "new class MyClass:",
        "correct_answer": "A",
        "explanation": "Python-da klass 'class' açar sözü ilə təyin edilir"
    },
    {
        "category": "oop",
        "question_text": "OOP-nin əsas prinsiplərindən hansı məlumatları gizlətmək prosesidir?",
        "option_a": "Inheritance",
        "option_b": "Polymorphism",
        "option_c": "Encapsulation",
        "option_d": "Abstraction",
        "correct_answer": "C",
        "explanation": "Encapsulation məlumatları və metodları birləşdirərkən, gizli məlumatları qorumaq prosesidir"
    },
    {
        "category": "oop",
        "question_text": "Python-da konstruktor metod hansıdır?",
        "option_a": "__construct__",
        "option_b": "__init__",
        "option_c": "__new__",
        "option_d": "constructor",
        "correct_answer": "B",
        "explanation": "__init__ Python-da konstruktor metoddur və obyekt yaradılarkən çağrılır"
    },
    {
        "category": "oop",
        "question_text": "Inheritance nədir?",
        "option_a": "Yeni klass yaratmaq",
        "option_b": "Bir klassın digər klassdan xüsusiyyətlərini miras alması",
        "option_c": "Metodları silmək",
        "option_d": "Dəyişənləri dəyişmək",
        "correct_answer": "B",
        "explanation": "Inheritance bir klassın digər klassın xüsusiyyətlərini və metodlarını miras alması prosesidir"
    },
    {
        "category": "oop",
        "question_text": "Python-da hansı metod obyekt string kimi göstərildiyində çağrılır?",
        "option_a": "__str__",
        "option_b": "__print__",
        "option_c": "__display__",
        "option_d": "__show__",
        "correct_answer": "A",
        "explanation": "__str__ metodu obyekt string kimi göstərildiyində çağrılır"
    },
    {
        "category": "oop",
        "question_text": "Polymorphism nədir?",
        "option_a": "Çox sayda klass yaratmaq",
        "option_b": "Eyni interfeysə malik müxtəlif obyektlərin fərqli davranışlar göstərməsi",
        "option_c": "Klassları silmək",
        "option_d": "Dəyişənləri dəyişmək",
        "correct_answer": "B",
        "explanation": "Polymorphism eyni interfeysə malik müxtəlif obyektlərin fərqli davranışlar göstərməsi deməkdir"
    },
    {
        "category": "oop",
        "question_text": "Python-da private dəyişənlər necə göstərilir?",
        "option_a": "private keyword ilə",
        "option_b": "_ ilə başlayaraq",
        "option_c": "__ ilə başlayaraq",
        "option_d": "Python-da private yoxdur",
        "correct_answer": "C",
        "explanation": "Python-da __ ilə başlayan dəyişənlər name mangling ilə 'private' kimi işlədilir"
    },
    {
        "category": "oop",
        "question_text": "super() funksiyası nə üçün istifadə olunur?",
        "option_a": "Yeni obyekt yaratmaq",
        "option_b": "Ana klassın metodlarına müraciət etmək",
        "option_c": "Klasları silmək",
        "option_d": "Dəyişənləri dəyişmək",
        "correct_answer": "B",
        "explanation": "super() funksiyası ana klassın metodlarına müraciət etmək üçün istifadə olunur"
    },
    {
        "category": "oop",
        "question_text": "Method overriding nədir?",
        "option_a": "Yeni metod yaratmaq",
        "option_b": "Ana klassın metodunu uşaq klassda yenidən təyin etmək",
        "option_c": "Metodları silmək",
        "option_d": "Metodların sayını artırmaq",
        "correct_answer": "B",
        "explanation": "Method overriding ana klassın metodunu uşaq klassda yenidən təyin etmək prosesidir"
    },
    {
        "category": "oop",
        "question_text": "Python-da @property decorator nə üçün istifadə olunur?",
        "option_a": "Metodları silmək",
        "option_b": "Getter və setter metodlar yaratmaq",
        "option_c": "Klassları birləşdirmək",
        "option_d": "Dəyişənləri artırmaq",
        "correct_answer": "B",
        "explanation": "@property decorator getter və setter metodlar yaratmaq üçün istifadə olunur"
    },

    # Data Structures (Məlumat Strukturları)
    {
        "category": "data_structures",
        "question_text": "Python-da list-ə element əlavə etmək üçün hansı metoddan istifadə olunur?",
        "option_a": "add()",
        "option_b": "append()",
        "option_c": "insert()",
        "option_d": "push()",
        "correct_answer": "B",
        "explanation": "append() metodu list-in sonuna element əlavə etmək üçün istifadə olunur"
    },
    {
        "category": "data_structures",
        "question_text": "Python-da dictionary-də key-value cütü əlavə etmək üçün hansı sintaksisdən istifadə olunur?",
        "option_a": "dict.add(key, value)",
        "option_b": "dict[key] = value",
        "option_c": "dict.insert(key, value)",
        "option_d": "dict.put(key, value)",
        "correct_answer": "B",
        "explanation": "Dictionary-də key-value cütü əlavə etmək üçün dict[key] = value sintaksisindən istifadə olunur"
    },
    {
        "category": "data_structures",
        "question_text": "Set məlumat strukturunun əsas xüsusiyyəti nədir?",
        "option_a": "Elementlər sıraludur",
        "option_b": "Təkrarlanan elementlərə icazə verir",
        "option_c": "Yalnız unikal elementlər saxlayır",
        "option_d": "Yalnız ədədlər saxlayır",
        "correct_answer": "C",
        "explanation": "Set yalnız unikal elementlər saxlayır və təkrarlanan elementlərə icazə vermir"
    },
    {
        "category": "data_structures",
        "question_text": "Tuple və List arasında əsas fərq nədir?",
        "option_a": "Tuple daha sürətlidir",
        "option_b": "Tuple dəyişilməz, List dəyişiləndir",
        "option_c": "List daha az yaddaş istifadə edir",
        "option_d": "Fərq yoxdur",
        "correct_answer": "B",
        "explanation": "Tuple immutable (dəyişilməz), List isə mutable (dəyişilən) məlumat strukturudur"
    },
    {
        "category": "data_structures",
        "question_text": "Stack məlumat strukturunun prinsip nədir?",
        "option_a": "FIFO (First In, First Out)",
        "option_b": "LIFO (Last In, First Out)",
        "option_c": "Random Access",
        "option_d": "Sorted Access",
        "correct_answer": "B",
        "explanation": "Stack LIFO (Last In, First Out) prinsipinə əsasən işləyir"
    },
    {
        "category": "data_structures",
        "question_text": "Queue məlumat strukturunun prinsip nədir?",
        "option_a": "LIFO (Last In, First Out)",
        "option_b": "FIFO (First In, First Out)",
        "option_c": "Random Access",
        "option_d": "Sorted Access",
        "correct_answer": "B",
        "explanation": "Queue FIFO (First In, First Out) prinsipinə əsasən işləyir"
    },
    {
        "category": "data_structures",
        "question_text": "Python-da list-in uzunluğunu necə öyrənmək olar?",
        "option_a": "list.size()",
        "option_b": "list.length()",
        "option_c": "len(list)",
        "option_d": "list.count()",
        "correct_answer": "C",
        "explanation": "len() funksiyası list-in uzunluğunu qaytarır"
    },
    {
        "category": "data_structures",
        "question_text": "Dictionary-də key mövcud olub olmadığını yoxlamaq üçün hansı operatordan istifadə olunur?",
        "option_a": "is",
        "option_b": "in",
        "option_c": "has",
        "option_d": "exists",
        "correct_answer": "B",
        "explanation": "'in' operatoru dictionary-də key-in mövcudluğunu yoxlamaq üçün istifadə olunur"
    },
    {
        "category": "data_structures",
        "question_text": "List comprehension nədir?",
        "option_a": "List-i sıralamaq üçün metod",
        "option_b": "List yaratmaq üçün qısa sintaksis",
        "option_c": "List-i silmək üçün üsul",
        "option_d": "List-i kopyalamaq üçün üsul",
        "correct_answer": "B",
        "explanation": "List comprehension list yaratmaq üçün qısa və səmərəli sintaksisdir"
    },
    {
        "category": "data_structures",
        "question_text": "Linked List-in List-dən fərqi nədir?",
        "option_a": "Linked List daha sürətlidir",
        "option_b": "Linked List elementləri yaddaşda ardıcıl saxlanmır",
        "option_c": "List daha çox yaddaş istifadə edir",
        "option_d": "Fərq yoxdur",
        "correct_answer": "B",
        "explanation": "Linked List-də elementlər yaddaşda ardıcıl saxlanmır, pointer-lər vasitəsilə bağlanır"
    }
]

async def seed_questions():
    print("Suallar əlavə edilir...")
    
    # Clear existing questions
    await db.questions.delete_many({})
    print("Mövcud suallar silindi")
    
    # Insert new questions
    result = await db.questions.insert_many(questions_data)
    print(f"{len(result.inserted_ids)} sual əlavə edildi")
    
    # Show count by category
    for category in ["python_syntax", "algorithms", "oop", "data_structures"]:
        count = await db.questions.count_documents({"category": category})
        print(f"{category}: {count} sual")

if __name__ == "__main__":
    asyncio.run(seed_questions())