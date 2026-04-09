from rest_framework.permissions import BasePermission

class BookManagementPerm(BasePermission):

    def has_permission(self, request, view):
        
        if view.action == 'create':
            return request.user.has_perm('books.add_book')
        if view.action in ['update', 'partial_update']:
            return request.user.has_perm('books.change_book')
        
        return True

class AuthorEditorPerm(BasePermission):

    def has_permission(self, request, view):
        
        if view.action == 'create':
            return request.user.has_perm('books.add_author')
        if view.action == 'delete':
            return request.user.has_perm('books.delete_author')
        
        return True

class BorrowPerm(BasePermission):

    def has_permission(self, request, view):
        
        if view.action == 'delete':
            return request.user.has_perm('books.delete_borrow_record')
        if view.action in ['update', 'partial_update']:
            return request.user.has_perm('books.change_borrow_record')
        
        return True

class RealUsersPerm(BasePermission):
   def has_permission(self, request, view):
        if view.action == 'borrow_book' :
          return request.user.has_perm('books.can_borrow_book')
        if view.action == 'return_book':
            return request.user.has_perm('books.can_return_book')
        # others halkan gali sida return
        return True