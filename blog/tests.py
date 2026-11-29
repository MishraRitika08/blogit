from django.test import TestCase
from django.contrib.auth.models import User
from blog.models import Post, Comment
from django.urls import reverse


class PostModelTest(TestCase): 
# Django's test runner discovers test methods inside test classes that 
# inherit from testing classes like TestCase.

    def setUp(self):
        self.user = User.objects.create_user(
            username = "testuser", 
            password = "testpassword"
        )
        self.user1 = User.objects.create_user(
            username = "testuser1", 
            password = "testpassword1"
        )
        self.user2 = User.objects.create_user(
            username = "testuser2",
            password = "testpassword2"
        )
        self.post = Post.objects.create(
            author=self.user1,
            title="Original Title",
            content="Original Content"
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

    def test_diff_user_cant_edit(self):
        self.client.login(username = "user2", password = "testpassword2")
        response = self.client.post(
            reverse('blog:blog_update', args=[self.post.id]),{
                "title" : "my upatated title", 
                "content" : "my updated content"
            }
        )
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db() 
        # refresh_from_db() doesn't undo a change.
        # It brings the latest database state into your Python object (here post)so that the
        # assertion checks the latest data. It would've been possibe that the db might have changed becouse of the bug
        # in view but to let that db change get reflected in th epost object here we use refresh_from_db() method.
        self.assertEqual(self.post.title, "Original Title")
        self.assertEqual(self.post.content, "Original Content")

    def test_unauth_user_can_create_post(self):
        response = self.client.post(
            reverse('blog:create_blog'),{
                "title" : "my title", 
                "content" : "my content"
            }
        )
        self.assertEqual(response.status_code, 302)


    def test_home_page_loads(self):
        response = self.client.get(reverse('blog:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/home.html')
        self.assertContains(response, "Original Title")

    
    def test_dashboard_loads(self):
        self.client.login(username="testuser1", password="testpassword1")
        response = self.client.get(reverse('blog:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/dashboard.html')

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('blog:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_author_can_delete_post(self):
        self.client.login(username="testuser1", password="testpassword1")
        response = self.client.post(reverse('blog:blog_delete', args=[self.post.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_other_user_cannot_delete_post(self):
        self.client.login(username="testuser2", password="testpassword2")
        response = self.client.post(reverse('blog:blog_delete', args=[self.post.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(id=self.post.id).exists())

    def test_empty_title_not_created(self):
        self.client.login(username="testuser1", password="testpassword1")
        count = Post.objects.count()
        response = self.client.post(
            reverse('blog:create_blog'),
            {"title": "", "content": "some content"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Post.objects.count(), count)

    def test_missing_post_returns_404(self):
        response = self.client.get(reverse('blog:blog_detail', args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_add_comment(self):
        self.client.login(username="testuser2", password="testpassword2")
        response = self.client.post(
            reverse('blog:add_comment', args=[self.post.id]),
            {"content": "Nice post"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Comment.objects.filter(post=self.post, author=self.user2, content="Nice post").exists()
        )

    def test_delete_comment(self):
        comment = Comment.objects.create(
            author=self.user2, post=self.post, content="Nice post"
        )
        self.client.login(username="testuser2", password="testpassword2")
        response = self.client.post(reverse('blog:delete_comment', args=[comment.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

    def test_other_user_cannot_delete_comment(self):
        comment = Comment.objects.create(
            author=self.user2, post=self.post, content="Nice post"
        )
        self.client.login(username="testuser1", password="testpassword1")
        self.client.post(reverse('blog:delete_comment', args=[comment.pk]))
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())