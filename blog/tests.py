from django.test import TestCase
from django.contrib.auth.models import User
from blog.models import Post


class PostModelTest(TestCase): 
# Django's test runner discovers test methods inside test classes that 
# inherit from testing classes like TestCase.

    def setUp(self):
        self.user = User.objects.create_user(
            username = "testuser", 
            password = "testpassword"
        )

    def test_post_creation(self): #C
        post = Post.objects.create(
            author = self.user,
            title = "this is the title", 
            content = "content of the post"
        )
        self.assertEqual(post.title, "this is the title")
        self.assertEqual(post.content, "content of the post")
        self.assertEqual(post.author.username, "testuser")

    def test_post_count(self): #R
        count_prev = Post.objects.count()
        Post.objects.create(
            author = self.user,
            title = "title of post", 
            content = "content of post"
        )
        final_count = Post.objects.count()
        self.assertEqual(final_count, count_prev+1)

    def test_post_author(self):
        Post.objects.create(
            author = self.user,
            title = "t",
            content = 'c'
        )
        author_mypost = Post.objects.get(author = self.user).author
        self.assertEqual(self.user.posts.count() , 1)      
        self.assertEqual(self.user, author_mypost)

    def test_post_ordering(self):
        post1 = Post.objects.create(
            author = self.user,
            title = "t1",
            content = 'c1'
        )
        post2 = Post.objects.create(
            author = self.user,
            title = "t2",
            content = 'c2'
        )
        posts = Post.objects.all()
        self.assertEqual(posts[0], post2)
        self.assertEqual(posts[1], post1)



    
