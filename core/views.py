from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Count
from .forms import *
from .models import *

# ==================== AUTHENTICATION ====================

def register_seeker(request):
    if request.method == 'POST':
        u_form = UserRegisterForm(request.POST)
        p_form = SeekerProfileForm(request.POST, request.FILES)
        if u_form.is_valid() and p_form.is_valid():
            user = u_form.save()
            profile = p_form.save(commit=False)
            profile.user = user
            profile.save()
            login(request, user)
            messages.success(request, 'Seeker account created successfully!')
            return redirect('home')
    else:
        u_form = UserRegisterForm()
        p_form = SeekerProfileForm()
    return render(request, 'register.html', {'u_form': u_form, 'p_form': p_form, 'role': 'seeker'})

def register_company(request):
    if request.method == 'POST':
        u_form = UserRegisterForm(request.POST)
        c_form = CompanyRegisterForm(request.POST)
        if u_form.is_valid() and c_form.is_valid():
            user = u_form.save()
            company = c_form.save(commit=False)
            company.user = user
            company.save()
            login(request, user)
            messages.success(request, 'Company account created successfully!')
            return redirect('home')
    else:
        u_form = UserRegisterForm()
        c_form = CompanyRegisterForm()
    return render(request, 'register.html', {'u_form': u_form, 'c_form': c_form, 'role': 'company'})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password!')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('home')

# ==================== HOME & JOB LISTING ====================

def home(request):
    jobs = Job.objects.all().order_by('-created_at')[:6]
    total_jobs = Job.objects.count()
    total_companies = Company.objects.count()
    total_applications = Application.objects.count()
    context = {
        'jobs': jobs,
        'total_jobs': total_jobs,
        'total_companies': total_companies,
        'total_applications': total_applications,
    }
    return render(request, 'home.html', context)

def job_list(request):
    jobs = Job.objects.all()
    query = request.GET.get('q')
    if query:
        jobs = jobs.filter(title__icontains=query) | jobs.filter(company__company_name__icontains=query)
    location = request.GET.get('location')
    if location:
        jobs = jobs.filter(location__icontains=location)
    return render(request, 'job_list.html', {'jobs': jobs})

# ==================== JOB DETAIL & APPLY ====================

def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    applied = False
    if request.user.is_authenticated and hasattr(request.user, 'seeker'):
        applied = Application.objects.filter(seeker=request.user.seeker, job=job).exists()
    return render(request, 'job_detail.html', {'job': job, 'applied': applied})

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if not hasattr(request.user, 'seeker'):
        messages.error(request, 'Only job seekers can apply!')
        return redirect('home')
    seeker = request.user.seeker
    if not seeker.resume:
        messages.warning(request, 'Please upload your resume first from your dashboard!')
        return redirect('seeker_dashboard')
    if Application.objects.filter(seeker=seeker, job=job).exists():
        messages.info(request, 'You already applied for this job.')
        return redirect('job_detail', job_id=job.id)
    Application.objects.create(seeker=seeker, job=job)
    messages.success(request, 'Application submitted successfully!')
    return redirect('job_detail', job_id=job.id)

# ==================== SEEKER DASHBOARD ====================

@login_required
def seeker_dashboard(request):
    if not hasattr(request.user, 'seeker'):
        messages.error(request, 'You are not a job seeker!')
        return redirect('home')
    seeker = request.user.seeker
    applications = Application.objects.filter(seeker=seeker).select_related('job')
    return render(request, 'dashboard/seeker_dashboard.html', {
        'seeker': seeker,
        'applications': applications
    })

# ==================== COMPANY DASHBOARD & CRUD ====================

@login_required
def company_dashboard(request):
    if not hasattr(request.user, 'company'):
        messages.error(request, 'You are not a company!')
        return redirect('home')
    company = request.user.company
    jobs = Job.objects.filter(company=company)
    return render(request, 'dashboard/company_dashboard.html', {
        'company': company,
        'jobs': jobs
    })

@login_required
def post_job(request):
    if not hasattr(request.user, 'company'):
        messages.error(request, 'Only companies can post jobs!')
        return redirect('home')
    company = request.user.company
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = company
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('company_dashboard')
    else:
        form = JobForm()
    return render(request, 'post_job.html', {'form': form, 'edit': False})

@login_required
def edit_job(request, job_id):
    if not hasattr(request.user, 'company'):
        messages.error(request, 'Only companies can edit jobs!')
        return redirect('home')
    job = get_object_or_404(Job, id=job_id, company=request.user.company)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('company_dashboard')
    else:
        form = JobForm(instance=job)
    return render(request, 'post_job.html', {'form': form, 'edit': True})

@login_required
def delete_job(request, job_id):
    if not hasattr(request.user, 'company'):
        messages.error(request, 'Only companies can delete jobs!')
        return redirect('home')
    job = get_object_or_404(Job, id=job_id, company=request.user.company)
    job.delete()
    messages.success(request, 'Job deleted successfully!')
    return redirect('company_dashboard')

# ==================== COMPANY: VIEW APPLICANTS & UPDATE STATUS ====================

@login_required
def job_applicants(request, job_id):
    if not hasattr(request.user, 'company'):
        messages.error(request, 'Access denied.')
        return redirect('home')
    job = get_object_or_404(Job, id=job_id, company=request.user.company)
    applications = Application.objects.filter(job=job).select_related('seeker__user')
    return render(request, 'dashboard/job_applicants.html', {
        'job': job,
        'applications': applications
    })

@login_required
def update_application_status(request, app_id):
    if request.method == 'POST':
        new_status = request.POST.get('status')
        application = get_object_or_404(Application, id=app_id)
        if application.job.company != request.user.company:
            messages.error(request, 'You are not authorized to change this.')
            return redirect('company_dashboard')
        application.status = new_status
        application.save()
        messages.success(request, f'Application status updated to {application.get_status_display()}.')
    return redirect('job_applicants', job_id=application.job.id)

# ==================== ADMIN DASHBOARD ====================

@staff_member_required
def admin_dashboard(request):
    total_users = User.objects.count()
    total_companies = Company.objects.count()
    total_jobs = Job.objects.count()
    total_apps = Application.objects.count()
    recent_apps = Application.objects.order_by('-applied_at')[:10]
    context = {
        'total_users': total_users,
        'total_companies': total_companies,
        'total_jobs': total_jobs,
        'total_apps': total_apps,
        'recent_apps': recent_apps,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)