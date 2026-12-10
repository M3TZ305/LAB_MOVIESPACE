def can_manage_movie(user, action):
    permission = f'movies.{action}_movie'
    if user.is_staff or user.is_superuser:
        return user.has_perm(permission)
    return permission in user.get_group_permissions()


def can_delete_any_review(user):
    return user.is_superuser or 'movies.delete_review' in user.get_group_permissions()


def catalogue_permissions(request):
    user = request.user
    return {
        'movie_actions': {action: can_manage_movie(user, action)
                          for action in ('add', 'change', 'delete')},
        'delete_any_review': can_delete_any_review(user),
    }
