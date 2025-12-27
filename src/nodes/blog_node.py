from __future__ import annotations

from src.states.blogstate import BlogState

class BlogNode:
    """
    Blog-generation nodes.
    """

    def __init__(self,llm):
        self.llm=llm

    
    def title_creation(self, state: BlogState):
        """
        Create a title for the blog.
        """

        topic = (state.get("topic") or "").strip()
        if not topic:
            return {}

        prompt = (
            "You are an expert blog content writer. Use Markdown formatting. "
            "Generate a single creative, SEO-friendly blog title for the topic: {topic}. "
            "Return only the title text."
        )

        system_message = prompt.format(topic=topic)
        response = self.llm.invoke(system_message)
        return {"blog": {"title": getattr(response, "content", str(response)).strip()}}
        
    def content_generation(self, state: BlogState):
        topic = (state.get("topic") or "").strip()
        if not topic:
            return {}

        title = (state.get("blog") or {}).get("title", "").strip()
        system_prompt = (
            "You are an expert blog writer. Use Markdown formatting. "
            "Write a detailed blog post with clear sections, bullets where helpful, and a short conclusion. "
            "Topic: {topic}."
        )
        system_message = system_prompt.format(topic=topic)
        response = self.llm.invoke(system_message)
        content = getattr(response, "content", str(response)).strip()
        return {"blog": {"title": title, "content": content}}

    def translate_blog(self, state: BlogState):
        """Translate the generated blog content into `current_language` if requested."""

        blog = state.get("blog") or {}
        title = (blog.get("title") or "").strip()
        content = (blog.get("content") or "").strip()
        target_language = (state.get("current_language") or "").strip()

        if not target_language:
            return {}

        prompt = (
            "You are a professional translator. Translate the following blog post into {language}. "
            "Preserve Markdown formatting and do not add new content.\n\n"
            "# Title\n{title}\n\n# Content\n{content}"
        )
        system_message = prompt.format(language=target_language, title=title, content=content)
        response = self.llm.invoke(system_message)
        translated = getattr(response, "content", str(response)).strip()
        return {"blog": {"title": title, "content": translated}}