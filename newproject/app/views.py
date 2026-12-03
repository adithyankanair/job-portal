from django.shortcuts import render,redirect
from django.contrib.auth import login,authenticate,logout
from django.contrib import messages
from .models import *
from datetime import datetime, timedelta
from django.db.models import Count
from django.http import JsonResponse
from django.contrib.auth.models import auth
from django.core.mail import send_mail
from django.conf import settings
import random,os
# Create your views here.

#------------------------------------------------common


def landing_page(request):
    return render(request,'landing_page.html')

def about(request):
    return render(request,'about.html')

def contact(request):
    return render(request,'contact.html')

def login_page(request):
    return render(request,'login_page.html')

def login_fun(request):
    if request.method=='POST':
        uname=request.POST['uname']
        pwd=request.POST['pass']
        user = authenticate(username=uname,password=pwd)
        if user is not None:
            if user.is_superuser:
                login(request,user)
                messages.info(request,f'Logged in as {uname}')
                return redirect('admin_db')
            elif user.user_type=='seeker':
                auth.login(request,user)
                messages.info(request,f'Logged in as {uname}')
                return redirect('seeker_db')
            elif user.user_type=='employer':
                auth.login(request,user)
                messages.info(request,f'Logged in as {uname}')
                return redirect('employer_db')
        else:
            messages.info(request,'Username or password is incorrect')
            return redirect('login_page')

def signup_page(request):
    return render(request,'signup_page.html')

def logout_user(request):
    logout(request)
    messages.info(request,'Logged out')
    return redirect('landing_page')

def reset_signup_page(request):
    return render(request,'signup_page.html')

def employer_reset_signup_page(request):
    return render(request,'employer_signup_page.html')

def reset_password_page(request):
    usr=CustomUser.objects.get(id=request.user.id)
    return render(request,'reset_password_page.html',{'user':usr})

def reset_password(request):
    if request.method=="POST":
        oldpass=request.POST['oldpass']
        newpass=request.POST['newpass']
        cpass=request.POST['cpass']
        if not request.user.check_password(oldpass):
            messages.error(request,'Current password is incorrect')
            return redirect('reset_password_page')
        if newpass==cpass:
            if len(newpass) < 8 or not any(char.isupper() for char in newpass) \
                or not any(char.isdigit() for char in newpass) \
                or not any(char in '!@#$%^&*()_+-=[]{}|;:,.<>?/~' for char in newpass):
                messages.error(request, 'Password must be at least 8 characters long and contain at least one uppercase letter, one digit, and one special character.')
                return redirect('reset_password_page')
            else:
                usr=CustomUser.objects.get(id=request.user.id)
                usr.set_password(newpass)
                usr.save()
                messages.success(request,'Password resetted successfully')
                return redirect('login_page')
        else:
            messages.error(request,'Passwords dont match')
            return redirect('reset_password_page')
        

def notification_page(request):
    notification=Notification.objects.filter(user_id=request.user.id).order_by('-created_at')
    usr=CustomUser.objects.get(id=request.user.id)
    return render(request,'notifications.html',{'notifications':notification,'user':usr})

def mark_as_read(request,id):
    notification=Notification.objects.get(id=id)
    notification.is_read=True
    notification.save()
    return redirect('notification_page')
#-------------------------------admin
def admin_db(request):
    s_count=CustomUser.objects.filter(user_type='seeker').count()
    e_count=CustomUser.objects.filter(user_type='employer').count()
    j_count=Job.objects.all().count()
    return render(request,'admin_db.html',{'s_count':s_count,'e_count':e_count,'j_count':j_count})
#----------------------------------admin==user
def view_seeker_page(request):
    usr=CustomUser.objects.filter(user_type='seeker').order_by('-date_joined')
    return render(request,'view_seeker_page.html',{'users':usr})

def view_employer_page(request):
    usr=CustomUser.objects.filter(user_type='employer').order_by('-date_joined')
    return render(request,'view_employer_page.html',{'users':usr})

def view_user_page(request):
    usr=CustomUser.objects.filter(is_superuser=0).order_by('-date_joined')
    return render(request,'view_users_page.html',{'users':usr})

def approve_seeker(request,id):
    usr=CustomUser.objects.get(id=id)
    usr.status='1'
    usr.save()
    usr1=CustomUser.objects.get(id=id)
    pas=str(random.randint(100000,999999))
    usr1.set_password(pas)
    usr1.save()
    user_uname=usr1.username
    user_email=usr1.email
    subject='Admin Approved'
    message='username:' +str(user_uname)+"\n"+'password:'+str(pas)+"\n"+'email:'+str(user_email)
    send_mail(subject,message,settings.EMAIL_HOST_USER,{user_email})
    messages.info(request,f' {usr.username} approved')
    return redirect('view_user_page')

def disapprove_seeker(request,id):
    usr=CustomUser.objects.get(id=id)
    usr.status='2'
    usr.save()
    user_email=usr.email
    subject='Admin disapproved'
    message='Admin have disapproved your request your access to site JHUB.com'
    send_mail(subject,message,settings.EMAIL_HOST_USER,{user_email}) 
    messages.info(request,f'{usr.username} disapproved')
    return redirect('view_user_page')

def verify_user(request,id):
    usr=CustomUser.objects.get(id=id)
    usr.is_verified=True
    usr.save()
    messages.info(request,f"{usr.username} verified")
    return redirect('profile_view_page',usr.id)

def block_seeker(request,id):
    usr=CustomUser.objects.get(id=id)
    usr.status='3'
    usr.save()
    messages.info(request,f'{usr.username} blocked')
    return redirect('view_user_page')

def unblock_seeker(request,id):
    usr=CustomUser.objects.get(id=id)
    usr.status='1'
    usr.save()
    messages.info(request,f'{usr.username} unblocked')
    return redirect('view_user_page')


    
def delete_seeker(request,id):
    usr=CustomUser.objects.get(id=id)
    usr.delete()
    messages.info(request,f'{usr.username} deleted')
    return redirect('view_user_page')


def profile_view_page(request,id):
    usr=CustomUser.objects.get(id=id)
    viewer=CustomUser.objects.get(id=request.user.id)
    if usr.user_type=='seeker':
        skr = Seeker.objects.filter(user_id=usr.id).first()
        job=None
        if skr:
            job=JobApplication.objects.filter(seeker_id=skr.id)
        return render(request,'profile_view_page.html',{'user':usr,'seeker':skr,'viewer':viewer,'jobs':job})
    elif usr.user_type=='employer':
        emp = Employer.objects.filter(user_id=usr.id).first()
        job=None
        if emp:
            job=Job.objects.filter(employer_id=emp.id).annotate(
        applicant_count=Count('jobapplication')
        )
        return render(request,'employer_profile_view_page.html',{'user':usr,'employer':emp,'viewer':viewer,'jobs':job})

#--------------------------admin==job
def view_jobs(request):
    job=Job.objects.annotate(applicant_count=Count('jobapplication'))
    job = job.filter(employer__user__status=1)
    return render(request,'view_jobs.html',{'jobs':job})

def approve_job(request,id):
    job=Job.objects.get(id=id)
    job.admin_approval='approved'
    job.save()
    msg=f'Admin approved {job.title} and is visibl now'
    e_url='view_posted_jobs'
    noti=Notification.objects.create(user_id=job.employer.user_id,message=msg,n_url=e_url)
    noti.save()
    #subscribe notification
    msg=f'{job.employer.company} posted a new job : {job.title}'
    subscribers= job.employer.subscribers.all()
    for seeker in subscribers:
        Notification.objects.create(user_id=seeker.user.id,message=msg,n_url='view_this_job',n_arg=job.id)
    messages.info(request,'Job approved')
    return redirect('view_jobs')

def disapprove_job(request,id):
    job=Job.objects.get(id=id)
    job.admin_approval='disapproved'
    job.save()
    messages.info(request,'Job disapproved')
    return redirect('view_jobs')

def view_this_job(request,id):
    job=Job.objects.filter(id=id).annotate(
        applicant_count=Count('jobapplication')
        ).first()
    skr=Seeker.objects.filter(user_id=request.user.id)
    return render(request,'view_this_job.html',{'job':job,'seeker':skr})



def admin_profile(request):
    usr=CustomUser.objects.get(id=request.user.id)
    return render(request,'admin_profile.html',{'user':usr})

def update_ad_profile_page(request):
    usr=CustomUser.objects.get(id=request.user.id)
    return render(request,'update_ad_profile_page.html',{'user':usr})

def update_ad_profile(request):
    if request.method=='POST':
        usr=CustomUser.objects.get(id=request.user.id)
        uname=request.POST['uname']
        if CustomUser.objects.filter(username=uname).exclude(id=usr.id).exists():
            messages.info(request,'Username not available')
            return redirect('update_ad_profile_page')
        usr.username=uname
        email=request.POST['mail']
        if CustomUser.objects.filter(email=email).exclude(id=usr.id).exists():
            messages.info(request,'Email not available')
            return redirect('update_ad_profile_page')
        if 'gmail.com' not in email:
            messages.info(request,'Invalid email')
            return redirect('update_ad_profile_page')
        usr.email=email
        img=request.FILES.get('img')
        if img:
            if usr.image:
                os.remove(usr.image.path)
            usr.image=img
        usr.save()
        messages.info(request,'Profile details updated')
        return redirect('admin_profile')
        
#------------seeker
def seeker_signup(request):
    if request.method=='POST':
        fname=request.POST['fname']
        lname=request.POST['lname']
        uname=request.POST['uname']
        if CustomUser.objects.filter(username=uname).exists():
            messages.info(request,'Username not available')
            return redirect('signup_page')
        email=request.POST['mail']
        if CustomUser.objects.filter(email=email).exists():
            messages.info(request,'Email not available')
            return redirect('signup_page')
        if 'gmail.com' not in email:
            messages.info(request,'Invalid email')
            return redirect('signup_page')
        phone=request.POST['no']
        if CustomUser.objects.filter(phone=phone).exists():
            messages.info(request,'Phone Number not available')
            return redirect('signup_page')
        if len(phone) <10:
            messages.info(request,'Invalid phone number')
            return redirect('signup_page')
        address=request.POST['address']
        img=request.FILES.get('img')
        usr_type=request.POST['usr_type']
        s=CustomUser.objects.create_user(first_name=fname,last_name=lname,username=uname,email=email,phone=phone,image=img,user_type=usr_type,address=address)
        s.save()
        msg=f'{uname} registered'
        url='view_seeker_page'
        noti=Notification.objects.create(user_id=1,message=msg,n_url=url)
        noti.save()
        subject='Registration confirmation'
        message='Registration is success,please wait for admin approval'
        send_mail(subject,"Hello "+uname+' '+message,settings.EMAIL_HOST_USER,{email})
        messages.success(request,'User registration success.Please wait for admin approval')
        return redirect('landing_page')

def seeker_db(request):
    job_type=request.GET.get('type')
    title=request.GET.get('title')
    location=request.GET.get('location')
    posted=request.GET.get('posted')
    #----filters
    skr=Seeker.objects.filter(user_id=request.user.id).first()
    job=Job.objects.filter(status='active',admin_approval='approved',employer__user__status=1)
    if title:
        job = job.filter(title__icontains=title)
    if location:
        job =job.filter(location__icontains=location)
    if posted:
        days=int(posted)
        days_from_posting=datetime.today()-timedelta(days=days)
        job = job.filter(created_at__gte=days_from_posting)
    if job_type:
        job = job.filter(job_type=job_type)
    return render(request,'seeker_db.html',{'seeker':skr,'jobs':job})

def apply_job(request,id):
    job=Job.objects.get(id=id)
    seeker=Seeker.objects.get(user_id=request.user.id)
    if JobApplication.objects.filter(job_id=job.id,seeker_id=seeker):
        messages.info(request,'You have already applied for this job')
        return redirect('seeker_db')
    JobApplication.objects.create(seeker_id=seeker.id,job=job)
    msg=f'{request.user.username} applied for {job.title}'
    url='view_this_job'
    url_arg=job.id
    noti=Notification.objects.create(user_id=1,message=msg,n_url=url,n_arg=url_arg)
    noti.save()
    e_url='view_posted_jobs'
    e_noti=Notification.objects.create(user_id=job.employer.user_id,message=msg,n_url=e_url)
    e_noti.save()
    messages.info(request,f'Applied for {job.title} in {job.employer.company}')
    return redirect('seeker_db')

def applied_jobs(request):
    status=request.GET.get('status')
    skr=Seeker.objects.get(user_id=request.user.id)
    all_job=JobApplication.objects.filter(seeker_id=skr.id)
    job=all_job
    if status:
        job=job.filter(status=status)
    return render(request,'applied_jobs_page.html',{'seeker':skr,'jobs':job,'any_job':all_job.exists(),'status':status})

def seeker_profile(request):
    usr=CustomUser.objects.get(id=request.user.id)
    skr = Seeker.objects.filter(user_id=usr.id).first()
    profile = skr is not None
    job=None
    if profile:
        skr=Seeker.objects.get(user_id=usr.id)
        job=JobApplication.objects.filter(seeker_id=skr.id)
    return render(request,'seeker_profile.html',{'user':usr,'seeker':skr,'p':profile,'jobs':job})

def complete_sprofile_page(request):
    usr=CustomUser.objects.get(id=request.user.id)
    return render(request,'complete_sprofile.html',{'user':usr})

def complete_sprofile(request):
    if request.method=='POST':
        u_id=request.user.id
        dob=request.POST['dob']
        hq=request.POST['hq']
        exp=request.POST['exp']
        resume=request.FILES.get('resume')
        skr=Seeker(user_id=u_id,dob=dob,hq=hq,exp=exp,resume=resume)
        skr.save()
        usr=CustomUser.objects.get(id=u_id)
        usr.profile_status=1
        usr.save()
        messages.info(request,'Details added !')
        return redirect('seeker_profile')
    

def update_sprofile_page(request):
    usr=CustomUser.objects.get(id=request.user.id)
    skr=Seeker.objects.get(user_id=request.user.id)
    return render(request,'update_sprofile.html',{'user':usr,'seeker':skr})

def update_sprofile(request):
    if request.method=='POST':
        usr=CustomUser.objects.get(id=request.user.id)
        usr.first_name=request.POST.get('fname')
        usr.last_name=request.POST['lname']
        uname=request.POST['uname']
        if CustomUser.objects.filter(username=uname).exclude(id=usr.id).exists():
            messages.info(request,'Username not available')
            return redirect('update_sprofile_page')
        usr.username=uname    
        email=request.POST['mail']
        if CustomUser.objects.filter(email=email).exclude(id=usr.id).exists():
            messages.info(request,'Email not available')
            return redirect('update_sprofile_page')
        if 'gmail.com' not in email:
            messages.info(request,'Invalid email')
            return redirect('update_sprofile_page')
        usr.email=email    
        phone=request.POST['no']
        if CustomUser.objects.filter(phone=phone).exclude(id=usr.id).exists():
            messages.info(request,'Phone Number not available')
            return redirect('update_sprofile_page')
        if len(phone) <10:
            messages.info(request,'Invalid phone number')
            return redirect('update_sprofile_page')
        usr.phone=phone
        img=request.FILES.get('img')
        if img:
            if usr.image:
                os.remove(usr.image.path)
            usr.image=img
        skr=Seeker.objects.get(user_id=usr.id)
        usr.save()
        skr.dob=request.POST['dob']
        skr.hq=request.POST['hq']
        skr.exp=request.POST['exp']
        resume=request.FILES.get('resume')
        if resume:
            if skr.resume:
                os.remove(skr.resume.path)
                skr.resume=resume
        messages.info(request,"Details updated")
        return redirect('seeker_profile')

def view_company_page(request,id):
    skr=Seeker.objects.get(user_id=request.user.id)
    subscribed_ids=skr.subscribed_companies.values_list('id',flat=True)
    emp=Employer.objects.get(id=id)
    job=Job.objects.filter(employer_id=emp.id).annotate(
        applicant_count=Count('jobapplication')
        )
    return render(request,'sview_company_page.html',{'employer':emp,'jobs':job,'subscribed_ids':subscribed_ids})

def subscribe_company(request,id):
    skr=Seeker.objects.get(user_id=request.user.id)
    emp=Employer.objects.get(id=id)
    skr.subscribed_companies.add(emp)
    skr.save() 
    messages.success(request,f'You have subscribed to {emp.company}')
    return redirect(view_company_page,emp.id)

def unsubscribe_company(request,id):
    skr=Seeker.objects.get(user_id=request.user.id)
    emp=Employer.objects.get(id=id)
    skr.subscribed_companies.remove(emp)
    skr.save()
    messages.success(request,f'You have Unsubscribed from {emp.company}')
    return redirect(view_company_page,emp.id)

#------employer
def employer_signup_page(request):
    return render(request,'employer_signup_page.html')

def employer_signup(request):
    if request.method=='POST':
        uname=request.POST['uname']
        if CustomUser.objects.filter(username=uname).exists():
            messages.info(request,'Username not available')
            return redirect('employer_signup_page')
        email=request.POST['mail']
        if CustomUser.objects.filter(email=email).exists():
            messages.info(request,'Email not available')
            return redirect('employer_signup_page')
        if 'gmail.com' not in email:
            messages.info(request,'Invalid email')
            return redirect('employer_signup_page')
        phone=request.POST['no']
        if CustomUser.objects.filter(phone=phone).exists():
            messages.info(request,'Phone Number not available')
            return redirect('employer_signup_page')
        if len(phone) <10:
            messages.info(request,'Invalid phone number')
            return redirect('employer_signup_page')
        usr_type=request.POST['usr_type']
        img=request.FILES.get('image')
        s=CustomUser.objects.create_user(username=uname,email=email,user_type=usr_type,image=img,phone=phone)
        s.save()
        company=request.POST['company']
        c_url=request.POST['c_url']
        c_address=request.POST['c_address']
        logo=request.FILES.get('logo')
        emp=Employer(user_id=s.id,company=company,company_website=c_url,address=c_address,company_logo=logo)
        emp.save()
        #noti
        msg=f'{uname} registered'
        n_url='view_employer_page'
        Notification.objects.create(user_id=1,message=msg,n_url=n_url)
        subject='Registration confirmation'
        message='Registration is success,please wait for admin approval'
        send_mail(subject,"Hello "+uname+' '+message,settings.EMAIL_HOST_USER,{email})
        messages.success(request,'Employer registration registration success.Please wait for admin approval')
        return redirect('landing_page')
    
def employer_db(request):
    emp=Employer.objects.get(user_id=request.user.id)
    posted = request.GET.get('posted_date')
    job_count=Job.objects.filter(employer_id=emp.id).count()
    job=None
    job=Job.objects.filter(employer_id=emp.id).annotate(
        applicant_count=Count('jobapplication')
        )
    if posted:
        days=int(posted)
        days_from_posting=datetime.today()-timedelta(days=days)
        job = job.filter(created_at__gte=days_from_posting)
    return render(request,'employer_db.html',{'jobs':job,'job_count':job_count,'posted':posted})
 
def new_job_page(request):
    emp = Employer.objects.filter(user_id=request.user.id).first()
    skills=Skill.objects.all()
    return render(request,'new_job_page.html',{'employer':emp,'skills':skills})

def add_job(request):
    if request.method=='POST':
        employer=Employer.objects.get(user_id=request.user.id)
        title=request.POST['jtitle']
        desc=request.POST['jdesc']
        sal_min=int(request.POST['sal-min'])
        sal_max=int(request.POST['sal-max'])
        location=request.POST['location']
        jexp=int(request.POST['jexp'])
        ldate=request.POST['ldate']
        jtype=request.POST['jtype']
        new=Job(employer_id=employer.id,title=title,description=desc,job_type=jtype,salary_min=sal_min,salary_max=sal_max,location=location,experience_req=jexp,deadline=ldate)
        new.save()
        selected_skills =request.POST.getlist('skills')
        new.skills_req.set(selected_skills)
        new.save()
        msg=f' New job posted by {request.user.username}'
        url='view_this_job'
        arg=new.id
        noti=Notification.objects.create(user_id=1,message=msg,n_url=url,n_arg=arg)
        noti.save()
        messages.info(request,f'Job has been posted for {title}')
        return redirect('new_job_page')

def view_posted_jobs(request):
    emp=Employer.objects.get(user_id=request.user.id)
    job=Job.objects.filter(employer_id=emp.id).annotate(
        applicant_count=Count('jobapplication')
    )
    return render(request,'posted_jobs.html',{'jobs':job})

def edit_job_page(request,id):
    job=Job.objects.get(id=id)
    skill=Skill.objects.all()
    return render(request,'edit_job_page.html',{'job':job,'skills':skill})

def edit_job(request,id):
    if request.method=='POST':
        job=Job.objects.get(id=id)
        job.title=request.POST['jtitle']
        job.description=request.POST['jdesc']
        job.job_type=request.POST['jtype']
        job.salary_min=request.POST['sal-min']
        job.salary_max=request.POST['sal-max']
        job.location=request.POST['location']
        job.experience_req=request.POST['exp']
        job.deadline=request.POST['ldate']
        selected_skills =request.POST.getlist('skills')
        job.skills_req.set(selected_skills)
        job.save()
        messages.info(request,'Job details updated')
        return redirect('view_posted_jobs')


def status_close(request,id):
    job=Job.objects.get(id=id)
    job.status='closed'
    job.save()
    #notification
    msg=f'{job.title} has closed recruitment'
    n_url='view_this_job'
    n_arg=job.id
    #for admin
    Notification.objects.create(user_id=1,message=msg,n_url=n_url,n_arg=n_arg)
    #for seekers
    jas=JobApplication.objects.filter(job_id=job.id)
    for ja in jas:
        Notification.objects.create(user_id=ja.seeker.user.id,message=msg,n_url=n_url,n_arg=n_arg)
    messages.info(request,'Changed job status to closed')
    return redirect('view_posted_jobs')

def applied_seekers(request,id):
    job=Job.objects.get(id=id)
    if request.user.user_type=='employer':
        JobApplication.objects.filter(job_id=id,status='pending').update(status='viewed')
    msg=f'{job.employer.user.first_name} has viewed application for {job.title}'
    n_url='view_this_job'
    n_arg=job.id
    jas=JobApplication.objects.filter(job_id=job.id)
    if request.user.user_type=='employer':
        for ja in jas:
            Notification.objects.get_or_create(user_id=ja.seeker.user.id,message=msg,n_url=n_url,n_arg=n_arg)
    return render(request,'applied_seekers.html',{'applications':jas})

def delete_job(request,id):
    job=Job.objects.get(id=id)
    messages.info(request,f'Deleted Job {job.title}')
    #--notification
    msg=f'{job.employer.company} deleted job {job.title}'
    skr=Seeker.objects.filter(jobapplication__job_id=job.id)
    for seeker in skr:
        Notification.objects.create(user_id=seeker.user.id,message=msg)
    job.delete()
    return redirect('view_posted_jobs')

def eprofile_page(request):
    emp = Employer.objects.get(user_id=request.user.id)
    job=Job.objects.filter(employer_id=emp.id).annotate(
        applicant_count=Count('jobapplication')
        ) 
    return render(request,'eprofile_page.html',{'jobs':job,'employer':emp})

def update_eprofile_page(request):
    emp=Employer.objects.get(user_id=request.user.id)
    return render(request,'update_eprofile_page.html',{'employer':emp})

def update_eprofile(request):
    if request.method=='POST':
        user=CustomUser.objects.get(id=request.user.id)
        uname=request.POST['uname']
        if CustomUser.objects.filter(username=uname).exclude(id=user.id).exists():
            messages.info(request,'Username not available')
            return redirect('update_eprofile_page')
        user.username=uname    
        email=request.POST['mail']
        if CustomUser.objects.filter(email=email).exclude(id=user.id).exists():
            messages.info(request,'Email not available')
            return redirect('update_eprofile_page')
        if 'gmail.com' not in email:
            messages.info(request,'Invalid email')
            return redirect('update_eprofile_page')
        user.email=email
        phone=request.POST['no']
        if CustomUser.objects.filter(phone=phone).exclude(id=user.id).exists():
            messages.info(request,'Phone Number not available')
            return redirect('update_eprofile_page')
        if len(phone) <10:
            messages.info(request,'Invalid phone number')
            return redirect('update_eprofile_page')
        user.phone=phone    
        img=request.FILES.get('img')
        if img:
            if user.image:
                os.remove(user.image.path)
            user.image=img
        emp=Employer.objects.get(user_id=user.id)
        user.save()
        emp.company=request.POST['company']
        emp.company_website=request.POST['c_url']
        emp.address=request.POST['c_address']
        logo=request.FILES.get('logo')
        if logo:
            if emp.company_logo:
                os.remove(emp.company_logo.path)
            emp.company_logo=logo
        emp.save()
        messages.info(request,"Details updated")
        return redirect('eprofile_page')




    
def accept_seeker(request,uid,jid):
    ja=JobApplication.objects.get(job_id=jid,seeker_id=uid)
    ja.status='accepted'
    ja.save()
    msg=f'You have been accepted for the job{ja.job.title}'
    n_url='view_this_job'
    n_arg=ja.job.id
    Notification.objects.create(user_id=ja.seeker.user.id,message=msg,n_url=n_url,n_arg=n_arg)
    return redirect('applied_seekers',jid)

def reject_seeker(request,uid,jid):
    ja=JobApplication.objects.get(job_id=jid,seeker_id=uid)
    ja.status='rejected'
    ja.save()
    return redirect('applied_seekers',jid)
    
def applicant_profile(request,uid,jid):
    if request.user.user_type=='employer':
        ja=JobApplication.objects.get(job_id=jid,seeker_id=uid)
        ja.status='profile-visited'
        ja.save()
        msg=f'{ja.job.employer.user.first_name} have viewed your profile'
        n_url='view_this_job'
        n_arg=ja.job.id
        Notification.objects.get_or_create(user_id=ja.seeker.user.id,message=msg,n_url=n_url,n_arg=n_arg)
    skr=Seeker.objects.get(id=uid)
    return render(request,'applicant_profile_view.html',{'seeker':skr})

def add_skill_page(request):
    skill=Skill.objects.all()
    return render(request,'add_skill_page.html',{'skills':skill})

def add_skill(request):
    if request.method=='POST':
        skill=request.POST.get('skill')
        Skill.objects.create(name=skill)
        messages.info(request,f'Added new skill {skill}')
        return redirect('add_skill_page')
    
def view_skills_page(request):
    return render(request,'view_skills_page.html')

def delete_skill(request,id):
    sk=Skill.objects.get(id=id)
    sk.delete()
    messages.info(request,f'Deleted  {sk.name}')
    return redirect('add_skill_page')
