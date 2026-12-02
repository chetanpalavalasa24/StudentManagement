from rest_framework.pagination import PageNumberPagination


class OptionalPagination(PageNumberPagination):
    """Lists are returned in full unless ?page= or ?page_size= is supplied."""

    page_size_query_param = "page_size"
    max_page_size = 200

    def paginate_queryset(self, queryset, request, view=None):
        if "page" not in request.query_params and "page_size" not in request.query_params:
            return None
        self.page_size = 10
        return super().paginate_queryset(queryset, request, view)
