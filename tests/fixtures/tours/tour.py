"""The guide and editor are separate entry points in this prototype."""
import sys


def guide_view():
    return "Sample tour"


def editor_view(action, title):
    if action == "preview":
        return "Preview: Sample tour"
    if action == "publish":
        return "Unavailable"
    raise ValueError(action)


if __name__ == "__main__":
    if sys.argv[1:] == ["guide"]:
        print(guide_view())
    else:
        print(editor_view(*sys.argv[1:]))
