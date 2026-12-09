def retrieve_context(vector_store, question):

    results = vector_store.similarity_search(
        question,
        k=4
    )

    context = "\n\n".join(
        document.page_content
        for document in results
    )

    return context, results