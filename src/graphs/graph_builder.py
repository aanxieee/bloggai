from langgraph.graph import StateGraph, START, END
from src.llms.groqllm import GroqLLM
from src.states.blogstate import BlogState
from src.nodes.blog_node import BlogNode

class GraphBuilder:
    def __init__(self,llm):
        self.llm=llm
        self.graph=StateGraph(BlogState)

    def build_topic_graph(self):
        """
        Build a graph to generate a blog based on a topic.

        This graph includes a minimal conditional route: if `current_language` is set
        to a non-English value, we translate the generated content.
        """
        self.blog_node_obj=BlogNode(self.llm)
        ## Nodes
        self.graph.add_node("title_creation", self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation",self.blog_node_obj.content_generation)
        self.graph.add_node("translate_blog", self.blog_node_obj.translate_blog)

        ## Edges
        self.graph.add_edge(START,"title_creation")
        self.graph.add_edge("title_creation","content_generation")

        def route_after_content(state: BlogState) -> str:
            lang = (state.get("current_language") or "en").strip().lower()
            if not lang or lang.startswith("en"):
                return "end"
            return "translate"

        self.graph.add_conditional_edges(
            "content_generation",
            route_after_content,
            {
                "translate": "translate_blog",
                "end": END,
            },
        )
        self.graph.add_edge("translate_blog", END)

        return self.graph
    
    def setup_graph(self,usecase):
        if usecase=="topic":
            self.build_topic_graph()

        return self.graph.compile()
    

## Below code is for the langsmith langgraph studio
llm=GroqLLM().get_llm()

## get the graph
graph_builder=GraphBuilder(llm)
graph=graph_builder.build_topic_graph().compile()

