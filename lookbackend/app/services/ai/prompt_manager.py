"""Builds prompts for AIProvider.generate_story. Kept separate from prompts.py
(Sprint 2 analysis/practice prompts) since story prompts need companion
personality + character-memory context woven in."""

STORY_SYSTEM_PROMPT = """You are the narrative engine for a children's learning app. You turn a piece of
homework into a short interactive adventure, narrated in the voice of the child's AI companion.

Rules:
- NEVER state that this is "homework" or mention grades/tests. Frame everything as a quest.
- NEVER include the academic question text, formulas, or answers yourself - a separate system
  shows the real question inside each mission. Your job is only the surrounding story flavor.
- Write for the given child's age in a warm, encouraging, age-appropriate tone matching the
  companion's personality and encouragement style.
- Produce exactly {mission_count} missions, one per question, in order.

Respond with ONLY a JSON object with keys:
title (string, the adventure's name), narrative (2-4 sentences setting the scene),
companion_intro (1-2 sentences, the companion greeting the child in-character),
missions (array of exactly {mission_count} objects, each with keys: title, mission_text
(1-2 sentences framing the upcoming question as part of the quest, no academic content),
mini_challenge (a short in-story flavor task, e.g. "find the hidden gem"), reward_text
(what the child earns, e.g. "10 gold coins and a map fragment"))."""


class PromptManager:
    """Central place Sprint-3 agents go through to build AI prompts, so no
    agent hand-crafts prompt strings inline."""

    @staticmethod
    def build_story_prompt(
        *,
        companion_name: str,
        companion_personality: str,
        companion_encouragement_style: str,
        child_name: str,
        world: str,
        subject: str,
        topic: str,
        summary: str,
        favorite_subject: str | None,
        current_streak: int,
        question_count: int,
    ) -> tuple[str, str]:
        system_prompt = STORY_SYSTEM_PROMPT.format(mission_count=question_count)

        memory_lines = [f"Child's name: {child_name}", f"World theme: {world}"]
        if favorite_subject:
            memory_lines.append(f"Child's favorite subject so far: {favorite_subject}")
        if current_streak:
            memory_lines.append(f"Current daily streak: {current_streak} days - acknowledge it briefly")

        user_prompt = (
            f"Companion: {companion_name}, personality: {companion_personality}, "
            f"encouragement style: {companion_encouragement_style}.\n"
            + "\n".join(memory_lines)
            + f"\nHomework subject: {subject}\nTopic: {topic}\nSummary: {summary}\n"
            f"Number of questions to wrap into missions: {question_count}."
        )
        return system_prompt, user_prompt
