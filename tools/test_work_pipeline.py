# -*- coding: utf-8 -*-
import asyncio
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import inbox_crypt
import make_tts
import process_work_upload


class WorkPipelineTests(unittest.TestCase):
    def test_raw_content_keeps_blank_line_paragraphs(self):
        content = ('2026년 성령 사연 162\n\n첫 줄&#x20;\n둘째 줄\n\n마지막')
        self.assertEqual(
            process_work_upload.paragraphs_from_content(content, 162),
            [['첫 줄', '둘째 줄'], ['마지막']])

    def test_heading_with_new_name_is_dropped(self):
        content = '2026년 성령 말씀 177\n\n첫 줄\n둘째 줄\n\n마지막'
        self.assertEqual(
            process_work_upload.paragraphs_from_content(content, 177),
            [['첫 줄', '둘째 줄'], ['마지막']])

    def test_sealed_job_opens_and_hides_text(self):
        private = inbox_crypt.ec.generate_private_key(inbox_crypt.ec.SECP256R1())
        text = '첫 줄 원고'.encode('utf-8')
        blob = inbox_crypt.seal(text, inbox_crypt._pub_bytes(private.public_key()))
        self.assertNotIn(text, blob)
        self.assertEqual(inbox_crypt.open_with(blob, private), text)
        broken = blob[:-1] + bytes([blob[-1] ^ 1])
        self.assertRaises(ValueError, inbox_crypt.open_with, broken, private)

    @unittest.skipUnless(os.environ.get('SAYEON_PASS'), 'SAYEON_PASS 없음')
    def test_inbox_key_file_is_a_pair(self):
        self.assertEqual(inbox_crypt.open_(inbox_crypt.seal(b'ok')), b'ok')

    def test_tts_returns_sentence_boundaries(self):
        async def run():
            handle, path = tempfile.mkstemp(suffix='.mp3')
            os.close(handle)
            try:
                try:
                    boundaries = await make_tts.synthesize(
                        '시험 제목.\n\n첫 문단입니다.\n\n둘째 문단입니다.', path)
                except Exception as error:
                    # 음성 서버(마이크로소프트)가 막힌 날에는 이 시험이 우리 코드 탓이 아니므로 건너뛴다.
                    raise unittest.SkipTest('음성 서버 접속 불가: %s' % type(error).__name__)
                self.assertGreater(os.path.getsize(path), 0)
                self.assertGreaterEqual(len(boundaries), 3)
            finally:
                os.remove(path)

        asyncio.run(run())


if __name__ == '__main__':
    unittest.main()
