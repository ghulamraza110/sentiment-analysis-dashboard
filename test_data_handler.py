import io
import unittest

from data_handler import parse_uploaded_file


class UploadedFile(io.BytesIO):
    def __init__(self, name: str, content: bytes):
        super().__init__(content)
        self.name = name


class ParseUploadedFileTests(unittest.TestCase):
    def test_accepts_uppercase_csv_extension(self):
        upload = UploadedFile('DATA.CSV', b'text\nhello\n')

        self.assertEqual(parse_uploaded_file(upload), ['hello'])

    def test_extracts_xquik_csv_tweet_text_column(self):
        upload = UploadedFile(
            'xquik.csv',
            b'\xef\xbb\xbfUser ID,Tweet Text\n123,Great launch!\n',
        )

        self.assertEqual(parse_uploaded_file(upload), ['Great launch!'])

    def test_extracts_xquik_json_tweet_text_field(self):
        upload = UploadedFile(
            'xquik.json',
            b'[{"tweetText":"Useful update"},{"tweetText":"Clear docs"}]',
        )

        self.assertEqual(
            parse_uploaded_file(upload),
            ['Useful update', 'Clear docs'],
        )

    def test_extracts_tweetclaw_jsonl_text_fields(self):
        upload = UploadedFile(
            'tweetclaw.JSONL',
            (
                b'{"reply_text":"First reply"}\n'
                b'{"full_text":"Second post"}\n'
            ),
        )

        self.assertEqual(
            parse_uploaded_file(upload),
            ['First reply', 'Second post'],
        )

    def test_normalizes_numeric_values_and_ignores_blank_rows(self):
        upload = UploadedFile(
            'values.csv',
            b'text\n123\n"  "\n456\n',
        )

        self.assertEqual(parse_uploaded_file(upload), ['123', '456'])

    def test_uses_first_column_when_no_text_alias_exists(self):
        upload = UploadedFile(
            'fallback.csv',
            b'caption,score\nGood result,1\n',
        )

        self.assertEqual(parse_uploaded_file(upload), ['Good result'])

    def test_rejects_unsupported_extensions(self):
        upload = UploadedFile('data.xml', b'<text>hello</text>')

        self.assertIsNone(parse_uploaded_file(upload))

    def test_rejects_malformed_json(self):
        upload = UploadedFile('data.json', b'{not-json}')

        self.assertIsNone(parse_uploaded_file(upload))


if __name__ == '__main__':
    unittest.main()
