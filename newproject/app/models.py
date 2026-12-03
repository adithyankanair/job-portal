from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class CustomUser(AbstractUser):
    TYPE_CHOICES = (
        ('seeker','Job seeker'),
        ('employer','Employer'),
        ('admin','Admin'),
    )
    address=models.CharField(max_length=255)
    phone=models.CharField(max_length=15)
    image=models.ImageField(upload_to='images/users',null=True)
    status=models.IntegerField(default=0)
    # 0-nothing 1-approved 2-disapproved 3-blocked
    user_type=models.CharField(max_length=15,choices=TYPE_CHOICES,default='seeker') 
    is_verified=models.BooleanField(default=False)
    profile_status=models.IntegerField(default=0)
    #0-pending,1-completed

    
class Skill(models.Model):
    name=models.CharField(max_length=255,unique=True)

class Seeker(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    dob=models.DateField(null=True,blank=True)
    hq=models.CharField(max_length=255,blank=True)
    exp=models.PositiveIntegerField(default=0)
    resume=models.FileField(upload_to="resumes/",blank=True,null=True)
    skills = models.ManyToManyField(Skill, blank=True)
    subscribed_companies = models.ManyToManyField('Employer',related_name='subscribers',blank=True)


class Employer(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    company=models.CharField(max_length=255)
    company_website=models.URLField(blank=True)
    company_logo=models.ImageField(upload_to='company_logos/',blank=True,null=True)
    address=models.CharField(max_length=255)

class Job(models.Model):
    JOB_TYPE_CHOICES= (
        ('full-time','Full Time'),
        ('part-time','Part Time'),
        ('intership','Intership'),
        ('contract','Contract'),
    )
    employer=models.ForeignKey(Employer,on_delete=models.CASCADE,null=True)
    title=models.CharField(max_length=255)
    description=models.CharField(max_length=255)
    job_type=models.CharField(max_length=20,choices=JOB_TYPE_CHOICES)
    salary_min=models.PositiveIntegerField(null=True)
    salary_max=models.PositiveBigIntegerField(null=True)
    location=models.CharField(max_length=200)
    experience_req=models.PositiveIntegerField(default=0)
    deadline=models.DateField(null=True,blank=True)
    status=models.CharField(max_length=20,default='active')
    skills_req = models.ManyToManyField(Skill, blank=True)
    admin_approval=models.CharField(max_length=20,default='pending')
    created_at=models.DateTimeField(auto_now_add=True,blank=True)

class JobApplication(models.Model):
    STATUS_CHOICES = (
        ('pending','Pending'),
        ('accepted','Accepted'),
        ('rejected','Rejected'),
        ('viewed','Viewed'),
        ('profile-visited','Profile visited'),
    )
    job=models.ForeignKey(Job,on_delete=models.CASCADE,null=True)
    seeker=models.ForeignKey(Seeker,on_delete=models.CASCADE,null=True)
    applied_at=models.DateTimeField(auto_now_add=True)
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')

class Notification(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    message=models.CharField(max_length=255)
    is_read=models.BooleanField(default=False)
    n_url=models.URLField(blank=True)
    n_arg=models.CharField(max_length=15,null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)