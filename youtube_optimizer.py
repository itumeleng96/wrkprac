#!/usr/bin/env python3
"""
YoutubeIQ — YouTube Content Optimizer
Powered by Claude AI — helps you craft SEO-optimized titles, descriptions, tags, and more.
"""

import os
import sys
import json
import argparse
import anthropic

MODEL = "claude-sonnet-4-6"


def get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable is not set.")
        print("Set it with: export ANTHROPIC_API_KEY=your_key_here")
        sys.exit(1)
    return anthropic.Anthropic(api_key=api_key)


def optimize_title(client: anthropic.Anthropic, topic: str, niche: str) -> dict:
    """Generate 5 SEO-optimized title options."""
    prompt = f"""You are an expert YouTube SEO strategist. Generate 5 highly clickable, SEO-optimized YouTube video titles for the following:

Topic: {topic}
Channel niche: {niche}

Requirements for each title:
- Between 50-70 characters for full visibility in search
- Include a primary keyword naturally
- Be compelling and curiosity-driven (use numbers, power words, or questions where appropriate)
- Avoid clickbait — deliver on the promise
- Match viewer search intent

Return ONLY valid JSON in this exact format:
{{
  "titles": [
    {{"title": "...", "why": "brief reason this works"}},
    {{"title": "...", "why": "brief reason this works"}},
    {{"title": "...", "why": "brief reason this works"}},
    {{"title": "...", "why": "brief reason this works"}},
    {{"title": "...", "why": "brief reason this works"}}
  ],
  "primary_keyword": "the main SEO keyword"
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return json.loads(message.content[0].text)


def generate_description(client: anthropic.Anthropic, title: str, topic: str, niche: str) -> dict:
    """Generate an SEO-optimized video description."""
    prompt = f"""You are a YouTube SEO expert. Write a complete, SEO-optimized YouTube video description for:

Title: {title}
Topic: {topic}
Channel niche: {niche}

The description must include:
1. A strong opening hook (first 2 lines visible before "Show more") — include the primary keyword
2. A 3-4 sentence summary of what the video covers
3. A timestamps section (use placeholder times like 0:00, 1:30, etc.)
4. A call-to-action (subscribe, like, comment)
5. 3-5 relevant hashtags at the bottom

Return ONLY valid JSON in this exact format:
{{
  "description": "the full description text with newlines as \\n",
  "hashtags": ["#tag1", "#tag2", "#tag3"],
  "character_count": 0
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    result = json.loads(message.content[0].text)
    result["character_count"] = len(result["description"])
    return result


def generate_tags(client: anthropic.Anthropic, title: str, topic: str, niche: str) -> dict:
    """Generate relevant YouTube tags."""
    prompt = f"""You are a YouTube SEO specialist. Generate an optimized set of YouTube tags for:

Title: {title}
Topic: {topic}
Channel niche: {niche}

Guidelines:
- Provide 20 tags total
- Mix of short-tail (1-2 words) and long-tail (3-5 words) keywords
- Include variations of the main keyword
- Include niche-specific tags
- Order from most to least relevant
- Keep each tag under 30 characters where possible

Return ONLY valid JSON in this exact format:
{{
  "tags": ["tag1", "tag2", ...],
  "primary_tags": ["top 5 most important tags"],
  "total_character_count": 0
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )
    result = json.loads(message.content[0].text)
    result["total_character_count"] = sum(len(t) for t in result["tags"])
    return result


def suggest_thumbnail(client: anthropic.Anthropic, title: str, topic: str) -> dict:
    """Suggest thumbnail design concepts."""
    prompt = f"""You are a YouTube thumbnail design expert. Suggest 3 high-CTR thumbnail concepts for:

Title: {title}
Topic: {topic}

For each concept provide:
- A bold 3-5 word text overlay (what text appears on the thumbnail)
- Color scheme recommendation
- Visual composition idea (what the background/main image should show)
- Emotion it evokes

Return ONLY valid JSON in this exact format:
{{
  "concepts": [
    {{
      "text_overlay": "...",
      "colors": "...",
      "composition": "...",
      "emotion": "..."
    }}
  ],
  "general_tips": ["tip1", "tip2", "tip3"]
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=768,
        messages=[{"role": "user", "content": prompt}],
    )
    return json.loads(message.content[0].text)


def seo_checklist(client: anthropic.Anthropic, title: str, description: str, tags: list) -> dict:
    """Run an SEO health check on the content."""
    prompt = f"""You are a YouTube SEO auditor. Evaluate the following YouTube video metadata:

Title: {title}
Description (first 200 chars): {description[:200]}
Number of tags: {len(tags)}
Tags sample: {", ".join(tags[:5])}

Score each category out of 10 and provide specific improvement tips.

Return ONLY valid JSON in this exact format:
{{
  "scores": {{
    "title": 0,
    "description": 0,
    "tags": 0,
    "overall": 0
  }},
  "strengths": ["strength1", "strength2"],
  "improvements": ["improvement1", "improvement2", "improvement3"],
  "verdict": "one sentence overall assessment"
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )
    return json.loads(message.content[0].text)


def print_section(title: str, char: str = "="):
    width = 60
    print(f"\n{char * width}")
    print(f"  {title}")
    print(f"{char * width}")


def run_full_optimization(topic: str, niche: str):
    """Run the full content optimization pipeline."""
    client = get_client()

    print(f"\nOptimizing YouTube content for: '{topic}'")
    print(f"Channel niche: {niche}")

    # Step 1: Titles
    print_section("TITLE SUGGESTIONS")
    print("Generating optimized titles...")
    title_data = optimize_title(client, topic, niche)
    for i, t in enumerate(title_data["titles"], 1):
        print(f"\n  {i}. {t['title']}")
        print(f"     Why: {t['why']}")
    print(f"\n  Primary keyword: {title_data['primary_keyword']}")

    # Pick the first title for subsequent steps
    chosen_title = title_data["titles"][0]["title"]
    print(f"\n  [Using title 1 for description/tags/thumbnail generation]")

    # Step 2: Description
    print_section("OPTIMIZED DESCRIPTION")
    print("Generating SEO description...")
    desc_data = generate_description(client, chosen_title, topic, niche)
    print(f"\n{desc_data['description']}")
    print(f"\n  Hashtags: {' '.join(desc_data['hashtags'])}")
    print(f"  Character count: {desc_data['character_count']}")

    # Step 3: Tags
    print_section("YOUTUBE TAGS")
    print("Generating tag set...")
    tag_data = generate_tags(client, chosen_title, topic, niche)
    print(f"\n  Top tags: {', '.join(tag_data['primary_tags'])}")
    print(f"\n  All tags ({len(tag_data['tags'])}):")
    print(f"  {', '.join(tag_data['tags'])}")
    print(f"\n  Total tag characters: {tag_data['total_character_count']}/500")

    # Step 4: Thumbnail
    print_section("THUMBNAIL CONCEPTS")
    print("Generating thumbnail concepts...")
    thumb_data = suggest_thumbnail(client, chosen_title, topic)
    for i, c in enumerate(thumb_data["concepts"], 1):
        print(f"\n  Concept {i}:")
        print(f"    Text overlay : {c['text_overlay']}")
        print(f"    Colors       : {c['colors']}")
        print(f"    Composition  : {c['composition']}")
        print(f"    Evokes       : {c['emotion']}")
    print(f"\n  General tips:")
    for tip in thumb_data["general_tips"]:
        print(f"    - {tip}")

    # Step 5: SEO Score
    print_section("SEO HEALTH CHECK")
    print("Running SEO audit...")
    seo_data = seo_checklist(client, chosen_title, desc_data["description"], tag_data["tags"])
    scores = seo_data["scores"]
    print(f"\n  Scores:")
    print(f"    Title       : {scores['title']}/10")
    print(f"    Description : {scores['description']}/10")
    print(f"    Tags        : {scores['tags']}/10")
    print(f"    Overall     : {scores['overall']}/10")
    print(f"\n  Strengths:")
    for s in seo_data["strengths"]:
        print(f"    + {s}")
    print(f"\n  Improvements:")
    for imp in seo_data["improvements"]:
        print(f"    ! {imp}")
    print(f"\n  Verdict: {seo_data['verdict']}")

    print_section("DONE", char="-")
    print("  Your optimized content is ready to use on YouTube!")
    print(f"  Tip: Test multiple titles using YouTube's A/B title feature (YT Studio).\n")


def run_quick_titles(topic: str, niche: str):
    """Quick mode: titles only."""
    client = get_client()
    print(f"\nGenerating titles for: '{topic}' ({niche})\n")
    title_data = optimize_title(client, topic, niche)
    for i, t in enumerate(title_data["titles"], 1):
        print(f"  {i}. {t['title']}")
        print(f"     {t['why']}\n")
    print(f"  Primary keyword: {title_data['primary_keyword']}\n")


def main():
    parser = argparse.ArgumentParser(
        description="YoutubeIQ — YouTube Content Optimizer powered by Claude AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full optimization
  python youtube_optimizer.py --topic "How to learn Python in 2025" --niche "programming tutorials"

  # Titles only (quick mode)
  python youtube_optimizer.py --topic "Budget travel tips" --niche "travel" --mode titles
        """,
    )
    parser.add_argument("--topic", required=True, help="Your video topic or working title")
    parser.add_argument("--niche", required=True, help="Your channel niche (e.g. 'cooking', 'tech reviews')")
    parser.add_argument(
        "--mode",
        choices=["full", "titles"],
        default="full",
        help="full = all optimizations (default), titles = quick title generation only",
    )

    args = parser.parse_args()

    if args.mode == "titles":
        run_quick_titles(args.topic, args.niche)
    else:
        run_full_optimization(args.topic, args.niche)


if __name__ == "__main__":
    main()
