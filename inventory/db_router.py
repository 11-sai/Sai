class DatabaseRouter:
    """A simple router that directs staff order related models to the `staff` database

    Models routed to `staff` DB:
      - StaffOrder
      - OrderItem

    Everything else stays on the `default` DB.
    """

    staff_models = {'stafforder', 'orderitem'}

    def db_for_read(self, model, **hints):
        if model._meta.model_name in self.staff_models:
            return 'staff'
        return 'default'

    def db_for_write(self, model, **hints):
        if model._meta.model_name in self.staff_models:
            return 'staff'
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        # Allow relations if both objects are in the same database or if one is in default/staff.
        db_obj1 = getattr(obj1._state, 'db', None)
        db_obj2 = getattr(obj2._state, 'db', None)
        if db_obj1 and db_obj2:
            return db_obj1 == db_obj2
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if model_name is None:
            return None
        if model_name.lower() in self.staff_models:
            return db == 'staff'
        # All other models go to default DB
        return db == 'default'
