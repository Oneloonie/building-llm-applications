from langchain_text_splitters import HTMLSectionSplitter
from langchain_core.documents import Document

headers_to_split_on = [("h1", "Header 1"), ("h2", "Header 2")]

html_string = """
<html>
    <body>
        <h1>UK Destinations</h1>
        <p>Welcome to the travel guide.</p>

        <h2>Cornwall</h2>
        <p>Cornwall is known for its stunning seaside resorts.</p>
        <p>It is located in the southwest of England.</p>

        <h2>Bath</h2>
        <p>Bath is famous for Roman baths and Georgian architecture.</p>
    </body>
</html>
"""

splitter = HTMLSectionSplitter(headers_to_split_on=headers_to_split_on)

docs = splitter.split_text(html_string)

for i, doc in enumerate(docs, 1):
    print(f"--- Document {i} ---")
    print("Content:")
    print(doc.page_content)
    print("Metadata:")
    print(doc.metadata)
    print()