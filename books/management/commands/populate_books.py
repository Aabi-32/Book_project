from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
from books.models import Author, Book
import random


class Command(BaseCommand):
    help = 'Populate the database with bulk authors and books'

    def handle(self, *args, **options):
        # Data for authors
        authors_data = [
            {
                'name': 'J.K. Rowling',
                'birth_date': '1965-07-31',
                'biography': 'British author, best known for the Harry Potter series',
                'nationality': 'British'
            },
            {
                'name': 'George R. R. Martin',
                'birth_date': '1948-09-20',
                'biography': 'American novelist, creator of A Song of Ice and Fire',
                'nationality': 'American'
            },
            {
                'name': 'Stephen King',
                'birth_date': '1947-09-21',
                'biography': 'American author of contemporary horror and suspense fiction',
                'nationality': 'American'
            },
            {
                'name': 'Agatha Christie',
                'birth_date': '1890-01-15',
                'biography': 'British mystery writer, creator of Poirot and Miss Marple',
                'nationality': 'British'
            },
            {
                'name': 'Isaac Asimov',
                'birth_date': '1920-01-02',
                'biography': 'American writer and professor, science fiction pioneer',
                'nationality': 'American'
            },
            {
                'name': 'Margaret Atwood',
                'birth_date': '1939-11-18',
                'biography': 'Canadian author known for dystopian fiction',
                'nationality': 'Canadian'
            },
            {
                'name': 'Paulo Coelho',
                'birth_date': '1947-08-24',
                'biography': 'Brazilian lyricist and novelist, author of The Alchemist',
                'nationality': 'Brazilian'
            },
            {
                'name': 'Harper Lee',
                'birth_date': '1926-04-28',
                'biography': 'American author of To Kill a Mockingbird',
                'nationality': 'American'
            },
            {
                'name': 'Haruki Murakami',
                'birth_date': '1949-01-09',
                'biography': 'Japanese writer known for magical realism',
                'nationality': 'Japanese'
            },
            {
                'name': 'Malcom Gladwell',
                'birth_date': '1963-09-03',
                'biography': 'Canadian author and journalist, known for non-fiction books',
                'nationality': 'Canadian'
            },
        ]

        # Books data with (title, author_name, isbn, published_year, genre, copies)
        books_data = [
            ('Harry Potter and the Philosopher\'s Stone', 'J.K. Rowling', '978-0439708180', 1997, 'Fiction', 5),
            ('Harry Potter and the Chamber of Secrets', 'J.K. Rowling', '978-0439064873', 1998, 'Fiction', 4),
            ('Harry Potter and the Prisoner of Azkaban', 'J.K. Rowling', '978-0439136365', 1999, 'Fiction', 3),
            ('A Game of Thrones', 'George R. R. Martin', '978-0553103540', 1996, 'Fiction', 5),
            ('A Clash of Kings', 'George R. R. Martin', '978-0553108033', 1998, 'Fiction', 4),
            ('A Storm of Swords', 'George R. R. Martin', '978-0553106633', 2000, 'Fiction', 4),
            ('The Shining', 'Stephen King', '978-0385333312', 1977, 'Fiction', 3),
            ('It', 'Stephen King', '978-0451191143', 1986, 'Fiction', 2),
            ('Misery', 'Stephen King', '978-0451160553', 1987, 'Fiction', 3),
            ('Murder on the Orient Express', 'Agatha Christie', '978-0062073556', 1934, 'Mystery', 4),
            ('Death on the Nile', 'Agatha Christie', '978-0062693556', 1937, 'Mystery', 3),
            ('And Then There Were None', 'Agatha Christie', '978-0062693655', 1939, 'Mystery', 5),
            ('Foundation', 'Isaac Asimov', '978-0553293357', 1951, 'Sci-Fi', 2),
            ('I, Robot', 'Isaac Asimov', '978-0553382563', 1950, 'Sci-Fi', 4),
            ('Robots and Empire', 'Isaac Asimov', '978-0553295894', 1985, 'Sci-Fi', 2),
            ('The Handmaid\'s Tale', 'Margaret Atwood', '978-0385490818', 1985, 'Fiction', 3),
            ('Oryx and Crake', 'Margaret Atwood', '978-0385424752', 2003, 'Sci-Fi', 2),
            ('The Blind Assassin', 'Margaret Atwood', '978-0385490079', 2000, 'Fiction', 2),
            ('The Alchemist', 'Paulo Coelho', '978-0062315007', 1988, 'Non-Fiction', 6),
            ('Zahir', 'Paulo Coelho', '978-0061150968', 2005, 'Fiction', 2),
            ('To Kill a Mockingbird', 'Harper Lee', '978-0061120084', 1960, 'Fiction', 5),
            ('Norwegian Wood', 'Haruki Murakami', '978-0375704024', 1987, 'Fiction', 3),
            ('Kafka on the Shore', 'Haruki Murakami', '978-1400079278', 2002, 'Fiction', 3),
            ('1Q84', 'Haruki Murakami', '978-0307476371', 2009, 'Fiction', 2),
            ('The Tipping Point', 'Malcom Gladwell', '978-0316316965', 2000, 'Non-Fiction', 4),
            ('Blink', 'Malcom Gladwell', '978-0316010665', 2005, 'Non-Fiction', 3),
            ('Outliers', 'Malcom Gladwell', '978-0316017923', 2008, 'Non-Fiction', 4),
        ]

        # Create Authors
        created_authors = 0
        for author_data in authors_data:
            author, created = Author.objects.get_or_create(
                name=author_data['name'],
                defaults={
                    'birth_date': author_data['birth_date'],
                    'biography': author_data['biography'],
                    'nationality': author_data['nationality']
                }
            )
            if created:
                created_authors += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_authors} authors')
        )

        # Create Books
        created_books = 0
        for book_title, author_name, isbn, pub_year, genre, copies in books_data:
            try:
                author = Author.objects.get(name=author_name)
                book, created = Book.objects.get_or_create(
                    isbn=isbn,
                    defaults={
                        'title': book_title,
                        'author': author,
                        'published': f'{pub_year}-01-15',
                        'genre': genre,
                        'available_copies': copies,
                        'total_copies': copies
                    }
                )
                if created:
                    created_books += 1
            except Author.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'Author {author_name} not found for book {book_title}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_books} books')
        )
        self.stdout.write(
            self.style.SUCCESS('Database population completed!')
        )
