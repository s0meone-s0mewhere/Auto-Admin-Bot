class NoNewsException(BaseException):
    def __str__(self):
        return "receieved empty news list"
    
class NotAnAdminException(BaseException):
    def __str__(self):
        return "this bot is not admin"
    
class TooMuchTrackedChannels(BaseException):
    def __str__(self):
        return "too much tracked channels"
    
class TooMuchTasks(BaseException):
    def __str__(self):
        return "too much tasks"