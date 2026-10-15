PAGE_SIZE_OPTIONS = (5, 10, 15, 20, 25)
DEFAULT_PAGE_SIZE = 25


def parse_page_size(value):
    try:
        page_size = int(value)
    except (TypeError, ValueError):
        return DEFAULT_PAGE_SIZE

    return page_size if page_size in PAGE_SIZE_OPTIONS else DEFAULT_PAGE_SIZE
