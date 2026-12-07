"""Render lesson tracks as MP3 using the Korean and Mandarin Edge voices."""
import argparse
import asyncio
import json
from pathlib import Path

import edge_tts

VOICES = {"ko": "ko-KR-SunHiNeural", "zh": "zh-CN-XiaoxiaoNeural"}

async def render(language, script):
    stream = edge_tts.Communicate(script, VOICES[language], rate="-8%")
    data = bytearray()
    async for chunk in stream.stream():
        if chunk["type"] == "audio":
            data.extend(chunk["data"])
    if not data or data[0] != 0xff:
        raise RuntimeError("Expected raw MPEG audio frames")
    return bytes(data)

async def main(lesson):
    data = json.loads((lesson / "lesson.json").read_text(encoding="utf-8"))
    words = [entry for card in data["characters"] for entry in card[4]]
    synthesis = data.get("synthesis", {
        "ko": "천지현황. 천, 지, 현, 황. 하늘 천. 땅 지. 검을 현. 누를 황. 하늘은 검고, 땅은 누렇다.",
        "zh": "天地玄黄。天地，玄黄。"
    })
    scripts = [
        [("ko", synthesis["ko"])],
        [("zh", synthesis["zh"])],
        [("ko", ". ".join(w[1] for w in words) + ".")],
        [part for _, ko, zh in words for part in [("ko", ko + "."), ("zh", zh.split("（")[0] + "。")]],
        [("ko", " ".join(ko for ko, _ in data["examples"]))],
        [("ko", " ".join(ko for _, ko, _ in data["dialogue"]))],
    ]
    limiter = asyncio.Semaphore(4)

    async def clip(language, sentence):
        async with limiter:
            return await render(language, sentence)

    async def track(entry, parts):
        frames = await asyncio.gather(*(clip(*part) for part in parts))
        (lesson / "audio" / (entry[0] + ".mp3")).write_bytes(b"".join(frames))

    (lesson / "audio").mkdir(exist_ok=True)
    await asyncio.gather(*(track(entry, parts) for entry, parts in zip(data["tracks"], scripts, strict=True)))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", type=Path)
    asyncio.run(main(parser.parse_args().lesson))
