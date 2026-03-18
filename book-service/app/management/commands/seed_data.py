"""
Management command để tạo dữ liệu mẫu cho Book Service.
Chạy: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from app.models import (
    Author, Publisher, Category, Language, BookFormat, Book
)


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu cho hệ thống (sách, tác giả, thể loại...)'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu mẫu...')

        # ── Ngôn ngữ ──────────────────────────────────────────────────────────
        lang_vi, _ = Language.objects.get_or_create(name='Tiếng Việt', defaults={'code': 'vi'})
        lang_en, _ = Language.objects.get_or_create(name='English', defaults={'code': 'en'})
        self.stdout.write('  ✓ Ngôn ngữ')

        # ── Định dạng sách ────────────────────────────────────────────────────
        fmt_pb, _ = BookFormat.objects.get_or_create(
            format_type='paperback', defaults={'description': 'Sách bìa mềm'}
        )
        fmt_hc, _ = BookFormat.objects.get_or_create(
            format_type='hardcover', defaults={'description': 'Sách bìa cứng'}
        )
        fmt_eb, _ = BookFormat.objects.get_or_create(
            format_type='ebook', defaults={'description': 'Sách điện tử'}
        )
        self.stdout.write('  ✓ Định dạng sách')

        # ── Thể loại ──────────────────────────────────────────────────────────
        categories = {
            'Văn học': 'Tiểu thuyết, truyện ngắn trong và ngoài nước',
            'Kinh tế': 'Sách về kinh doanh, tài chính, quản trị',
            'Kỹ năng sống': 'Phát triển bản thân, tư duy tích cực',
            'Khoa học - Công nghệ': 'Lập trình, CNTT, khoa học tự nhiên',
            'Lịch sử': 'Lịch sử Việt Nam và thế giới',
            'Thiếu nhi': 'Sách dành cho trẻ em và thiếu niên',
        }
        cat_objs = {}
        for name, desc in categories.items():
            obj, _ = Category.objects.get_or_create(name=name, defaults={'description': desc})
            cat_objs[name] = obj
        self.stdout.write('  ✓ Thể loại')

        # ── Tác giả ───────────────────────────────────────────────────────────
        authors_data = [
            {'name': 'Nguyễn Nhật Ánh', 'nationality': 'Việt Nam',
             'bio': 'Nhà văn Việt Nam nổi tiếng với các tác phẩm dành cho thiếu nhi và tuổi teen.'},
            {'name': 'Nam Cao', 'nationality': 'Việt Nam',
             'bio': 'Nhà văn hiện thực phê phán lớn của văn học Việt Nam hiện đại.'},
            {'name': 'Tô Hoài', 'nationality': 'Việt Nam',
             'bio': 'Nhà văn Việt Nam nổi tiếng với tác phẩm Dế Mèn Phiêu Lưu Ký.'},
            {'name': 'Dale Carnegie', 'nationality': 'Mỹ',
             'bio': 'Tác giả nổi tiếng thế giới về kỹ năng giao tiếp và phát triển bản thân.'},
            {'name': 'Napoleon Hill', 'nationality': 'Mỹ',
             'bio': 'Tác giả cuốn sách bán chạy nhất mọi thời đại về tư duy làm giàu.'},
            {'name': 'Robert T. Kiyosaki', 'nationality': 'Mỹ',
             'bio': 'Doanh nhân và tác giả nổi tiếng với loạt sách Rich Dad Poor Dad.'},
            {'name': 'Yuval Noah Harari', 'nationality': 'Israel',
             'bio': 'Nhà sử học và giáo sư đại học Hebrew, tác giả bộ ba Sapiens.'},
            {'name': 'Ngô Bảo Châu', 'nationality': 'Việt Nam',
             'bio': 'Giáo sư toán học, giải thưởng Fields Medal 2010.'},
        ]
        author_objs = {}
        for data in authors_data:
            obj, _ = Author.objects.get_or_create(
                name=data['name'],
                defaults={'nationality': data['nationality'], 'bio': data['bio']}
            )
            author_objs[data['name']] = obj
        self.stdout.write('  ✓ Tác giả')

        # ── Nhà xuất bản ──────────────────────────────────────────────────────
        publishers_data = [
            {'name': 'NXB Trẻ', 'address': 'TP. Hồ Chí Minh', 'email': 'nxbtre@nxbtre.com.vn'},
            {'name': 'NXB Kim Đồng', 'address': 'Hà Nội', 'email': 'kimdong@kimdong.com.vn'},
            {'name': 'NXB Tổng hợp TP.HCM', 'address': 'TP. Hồ Chí Minh', 'email': 'info@nxbhcm.com'},
            {'name': 'Alpha Books', 'address': 'Hà Nội', 'email': 'info@alphabooks.vn'},
            {'name': 'First News - Trí Việt', 'address': 'TP. Hồ Chí Minh', 'email': 'info@firstnews.com.vn'},
        ]
        pub_objs = {}
        for data in publishers_data:
            obj, _ = Publisher.objects.get_or_create(
                name=data['name'],
                defaults={'address': data['address'], 'email': data['email']}
            )
            pub_objs[data['name']] = obj
        self.stdout.write('  ✓ Nhà xuất bản')

        # ── Sách ──────────────────────────────────────────────────────────────
        books_data = [
            {
                'isbn': '9786041172067',
                'title': 'Tôi thấy hoa vàng trên cỏ xanh',
                'description': 'Câu chuyện tuổi thơ đẹp đẽ của hai anh em Thiều và Tường ở một làng quê miền Trung Việt Nam.',
                'price': 88000,
                'pages': 346,
                'stock_quantity': 50,
                'publication_date': '2010-01-01',
                'authors': ['Nguyễn Nhật Ánh'],
                'publisher': 'NXB Trẻ',
                'categories': ['Văn học', 'Thiếu nhi'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/orange/white?text=Hoa+Vang',
            },
            {
                'isbn': '9786041093041',
                'title': 'Cho tôi xin một vé đi tuổi thơ',
                'description': 'Hành trình trở về tuổi thơ kỳ diệu qua trí tưởng tượng của bốn đứa trẻ.',
                'price': 75000,
                'pages': 219,
                'stock_quantity': 35,
                'publication_date': '2008-01-01',
                'authors': ['Nguyễn Nhật Ánh'],
                'publisher': 'NXB Trẻ',
                'categories': ['Văn học', 'Thiếu nhi'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/green/white?text=Ve+Di+Tuoi+Tho',
            },
            {
                'isbn': '9786041145672',
                'title': 'Chí Phèo',
                'description': 'Tác phẩm hiện thực phê phán kinh điển về số phận người nông dân Việt Nam trong xã hội cũ.',
                'price': 65000,
                'pages': 200,
                'stock_quantity': 40,
                'publication_date': '1941-01-01',
                'authors': ['Nam Cao'],
                'publisher': 'NXB Tổng hợp TP.HCM',
                'categories': ['Văn học'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/brown/white?text=Chi+Pheo',
            },
            {
                'isbn': '9786041058019',
                'title': 'Dế Mèn Phiêu Lưu Ký',
                'description': 'Cuốn tiểu thuyết thiếu nhi nổi tiếng nhất của Việt Nam về chú dế mèn dũng cảm.',
                'price': 72000,
                'pages': 244,
                'stock_quantity': 60,
                'publication_date': '1941-01-01',
                'authors': ['Tô Hoài'],
                'publisher': 'NXB Kim Đồng',
                'categories': ['Văn học', 'Thiếu nhi'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/teal/white?text=De+Men',
            },
            {
                'isbn': '9786045841464',
                'title': 'Đắc nhân tâm',
                'description': 'Cuốn sách kỹ năng giao tiếp và ứng xử bán chạy nhất mọi thời đại của Dale Carnegie.',
                'price': 115000,
                'pages': 320,
                'stock_quantity': 100,
                'publication_date': '1936-01-01',
                'authors': ['Dale Carnegie'],
                'publisher': 'First News - Trí Việt',
                'categories': ['Kỹ năng sống'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/navy/white?text=Dac+Nhan+Tam',
            },
            {
                'isbn': '9786045840337',
                'title': 'Nghĩ giàu và làm giàu',
                'description': 'Bí quyết tư duy và hành động để đạt được thành công tài chính theo triết lý của Napoleon Hill.',
                'price': 105000,
                'pages': 432,
                'stock_quantity': 80,
                'publication_date': '1937-01-01',
                'authors': ['Napoleon Hill'],
                'publisher': 'First News - Trí Việt',
                'categories': ['Kỹ năng sống', 'Kinh tế'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/gold/black?text=Nghi+Giau',
            },
            {
                'isbn': '9786045841495',
                'title': 'Cha giàu cha nghèo',
                'description': 'Cuốn sách tài chính cá nhân nổi tiếng nhất thế giới, dạy về tư duy đầu tư và tự do tài chính.',
                'price': 125000,
                'pages': 336,
                'stock_quantity': 90,
                'publication_date': '1997-01-01',
                'authors': ['Robert T. Kiyosaki'],
                'publisher': 'First News - Trí Việt',
                'categories': ['Kinh tế', 'Kỹ năng sống'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/darkgreen/white?text=Cha+Giau',
            },
            {
                'isbn': '9786041162297',
                'title': 'Sapiens: Lược sử loài người',
                'description': 'Hành trình 70.000 năm của Homo sapiens từ thời tiền sử đến thế giới hiện đại.',
                'price': 189000,
                'pages': 568,
                'stock_quantity': 45,
                'publication_date': '2011-01-01',
                'authors': ['Yuval Noah Harari'],
                'publisher': 'NXB Trẻ',
                'categories': ['Lịch sử', 'Khoa học - Công nghệ'],
                'language': lang_vi,
                'book_format': fmt_hc,
                'image_url': 'https://placehold.co/200x280/purple/white?text=Sapiens',
            },
            {
                'isbn': '9786041147591',
                'title': 'Homo Deus: Lược sử tương lai',
                'description': 'Yuval Noah Harari khám phá tương lai của loài người trong kỷ nguyên trí tuệ nhân tạo.',
                'price': 179000,
                'pages': 456,
                'stock_quantity': 30,
                'publication_date': '2015-01-01',
                'authors': ['Yuval Noah Harari'],
                'publisher': 'NXB Trẻ',
                'categories': ['Lịch sử', 'Khoa học - Công nghệ'],
                'language': lang_vi,
                'book_format': fmt_hc,
                'image_url': 'https://placehold.co/200x280/black/white?text=Homo+Deus',
            },
            {
                'isbn': '9786043282801',
                'title': 'Mắt biếc',
                'description': 'Câu chuyện tình yêu đầu đời trong sáng và day dứt của Ngạn và Hà Lan.',
                'price': 85000,
                'pages': 248,
                'stock_quantity': 55,
                'publication_date': '1990-01-01',
                'authors': ['Nguyễn Nhật Ánh'],
                'publisher': 'NXB Trẻ',
                'categories': ['Văn học'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/skyblue/white?text=Mat+Biec',
            },
            {
                'isbn': '9786041172678',
                'title': 'Cà phê cùng Tony',
                'description': 'Những câu chuyện nhỏ về cuộc sống, công việc và thái độ sống tích cực từ tác giả Tony Buổi Sáng.',
                'price': 95000,
                'pages': 278,
                'stock_quantity': 70,
                'publication_date': '2014-01-01',
                'authors': ['Dale Carnegie'],
                'publisher': 'Alpha Books',
                'categories': ['Kỹ năng sống'],
                'language': lang_vi,
                'book_format': fmt_pb,
                'image_url': 'https://placehold.co/200x280/brown/white?text=Ca+Phe+Tony',
            },
            {
                'isbn': '9786041198302',
                'title': 'Lịch sử Việt Nam bằng tranh - Trọn bộ',
                'description': 'Bộ sách tranh lịch sử Việt Nam từ thời Hùng Vương đến hiện đại dành cho mọi lứa tuổi.',
                'price': 450000,
                'pages': 800,
                'stock_quantity': 20,
                'publication_date': '2020-01-01',
                'authors': ['Tô Hoài'],
                'publisher': 'NXB Kim Đồng',
                'categories': ['Lịch sử', 'Thiếu nhi'],
                'language': lang_vi,
                'book_format': fmt_hc,
                'image_url': 'https://placehold.co/200x280/red/white?text=Lich+Su+VN',
            },
        ]

        for data in books_data:
            book, created = Book.objects.get_or_create(
                isbn=data['isbn'],
                defaults={
                    'title': data['title'],
                    'description': data['description'],
                    'price': data['price'],
                    'pages': data['pages'],
                    'stock_quantity': data['stock_quantity'],
                    'publication_date': data['publication_date'],
                    'language': data['language'],
                    'book_format': data['book_format'],
                    'image_url': data.get('image_url'),
                }
            )
            if created:
                # Publisher
                publisher_name = data.get('publisher')
                if publisher_name and publisher_name in pub_objs:
                    book.publisher = pub_objs[publisher_name]
                    book.save()
                # Authors
                for author_name in data.get('authors', []):
                    if author_name in author_objs:
                        book.authors.add(author_objs[author_name])
                # Categories
                for cat_name in data.get('categories', []):
                    if cat_name in cat_objs:
                        book.categories.add(cat_objs[cat_name])

        self.stdout.write('  ✓ Sách ({} cuốn)'.format(len(books_data)))
        self.stdout.write(self.style.SUCCESS('\nDữ liệu mẫu đã được tạo thành công!'))
        self.stdout.write('  - {} ngôn ngữ'.format(Language.objects.count()))
        self.stdout.write('  - {} thể loại'.format(Category.objects.count()))
        self.stdout.write('  - {} tác giả'.format(Author.objects.count()))
        self.stdout.write('  - {} nhà xuất bản'.format(Publisher.objects.count()))
        self.stdout.write('  - {} sách'.format(Book.objects.count()))
