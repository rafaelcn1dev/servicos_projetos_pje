[0m[33m11:32:36,707 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[0m11:32:37,513 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-1) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: http://pje-1g-isolado.tjpe-producao-pje.svc.cluster.local:8080/1g/intercomunicacao?wsdl
[0m[0m11:32:37,524 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-1) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: http://pje-1g-isolado.tjpe-producao-pje.svc.cluster.local:8080/1g/intercomunicacao?wsdl
[0m[0m11:32:40,085 INFO  [org.hibernate.event.internal.DefaultDeleteEventListener] (default task-1) HHH000114: Handling transient entity in delete processing
[0m[31m11:32:40,087 ERROR [stderr] (default task-1) java.lang.Exception: Ocorreu um erro no sistema, contacte o administrador!
[0m[31m11:32:40,087 ERROR [stderr] (default task-1) 	at br.com.infox.cliente.home.AbstractIntercomunicacaoHome.enviarProcesso(AbstractIntercomunicacaoHome.java:167)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at br.com.infox.cliente.home.IntercomunicacaoRetornoHome.enviarProcesso(IntercomunicacaoRetornoHome.java:87)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at br.com.infox.cliente.home.IntercomunicacaoRetornoHome.retornar(IntercomunicacaoRetornoHome.java:74)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:77)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m11:32:40,088 ERROR [stderr] (default task-1) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.transaction.TransactionInterceptor$1.work(TransactionInterceptor.java:97)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.util.Work.workInTransaction(Work.java:61)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.transaction.TransactionInterceptor.aroundInvoke(TransactionInterceptor.java:91)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at br.com.infox.cliente.home.IntercomunicacaoRetornoHome_$$_javassist_seam_225.retornar(IntercomunicacaoRetornoHome_$$_javassist_seam_225.java)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.el.util.ReflectionUtil.invokeMethod(ReflectionUtil.java:335)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.el.util.ReflectionUtil.invokeMethod(ReflectionUtil.java:280)
[0m[31m11:32:40,089 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstMethodSuffix.getValue(AstMethodSuffix.java:59)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstValue.getValue(AstValue.java:67)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.ValueExpressionImpl.getValue(ValueExpressionImpl.java:186)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at com.sun.facelets.el.TagValueExpression.getValue(TagValueExpression.java:71)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstIdentifier.getValue(AstIdentifier.java:40)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstMethodSuffix.getParameters(AstMethodSuffix.java:27)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstMethodSuffix.getValue(AstMethodSuffix.java:59)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstMethodSuffix.invoke(AstMethodSuffix.java:65)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.parser.AstValue.invoke(AstValue.java:96)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at org.jboss.el.MethodExpressionImpl.invoke(MethodExpressionImpl.java:276)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at com.sun.facelets.el.TagMethodExpression.invoke(TagMethodExpression.java:68)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at javax.faces.component.MethodBindingMethodExpressionAdapter.invoke(MethodBindingMethodExpressionAdapter.java:88)
[0m[31m11:32:40,090 ERROR [stderr] (default task-1) 	at com.sun.faces.application.ActionListenerImpl.processAction(ActionListenerImpl.java:102)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at javax.faces.component.UICommand.broadcast(UICommand.java:387)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at org.ajax4jsf.component.AjaxActionComponent.broadcast(AjaxActionComponent.java:55)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at org.ajax4jsf.component.UIInclude.broadcast(UIInclude.java:170)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at org.ajax4jsf.component.AjaxViewRoot.processEvents(AjaxViewRoot.java:329)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at org.ajax4jsf.component.AjaxViewRoot.broadcastEventsForPhase(AjaxViewRoot.java:304)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at org.ajax4jsf.component.AjaxViewRoot.processPhase(AjaxViewRoot.java:261)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at org.ajax4jsf.component.AjaxViewRoot.processApplication(AjaxViewRoot.java:474)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at com.sun.faces.lifecycle.InvokeApplicationPhase.execute(InvokeApplicationPhase.java:82)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at com.sun.faces.lifecycle.LifecycleImpl.execute(LifecycleImpl.java:118)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:265)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
[0m[31m11:32:40,091 ERROR [stderr] (default task-1) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,092 ERROR [stderr] (default task-1) 	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m11:32:40,093 ERROR [stderr] (default task-1) 	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:53)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
[0m[31m11:32:40,094 ERROR [stderr] (default task-1) 	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.deployment.GlobalRequestControllerHandler.handleRequest(GlobalRequestControllerHandler.java:68)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:292)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler.access$100(ServletInitialHandler.java:81)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:138)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:135)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.core.ServletRequestContextThreadSetupAction$1.call(ServletRequestContextThreadSetupAction.java:48)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at io.undertow.servlet.core.ContextClassLoaderSetupAction$1.call(ContextClassLoaderSetupAction.java:43)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.security.SecurityContextThreadSetupAction.lambda$create$0(SecurityContextThreadSetupAction.java:105)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m11:32:40,095 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:272)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:104)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:326)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:812)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at datadog.trace.instrumentation.undertow.UndertowRunnableWrapper.run(UndertowRunnableWrapper.java:27)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
[0m[31m11:32:40,096 ERROR [stderr] (default task-1) 	at java.lang.Thread.run(Thread.java:750)
[0m[33m11:32:40,126 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:32:59,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[31m11:33:15,514 SEVERE [javax.enterprise.resource.webcontainer.jsf.lifecycle] (default task-5) JSF1054: (Phase ID: RESTORE_VIEW 1, View ID: ) Exception thrown during phase execution: javax.faces.event.PhaseEvent[source=com.sun.faces.lifecycle.LifecycleImpl@54a85d60]
[0m[0m11:33:15,516 INFO  [stdout] (default task-5) viewId:/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam - View /Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam não pode ser restaurada.
[0m[31m11:33:15,516 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) ---------------------------------------------
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) 
Data/Hora: 22-09-2026 11:33:15
 | Host: pje-2g-isolado-0.pje-2g-isolado.tjpe-producao-pje.svc.cluster.local
 | URL: https://pje.cloud.tjpe.jus.br/2g/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam
 | Login: Falha ao obter
 | Nome do usurio: Falha ao obter
 | Perfil: null
 |  
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) e.getMessage(): viewId:/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam - View /Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam não pode ser restaurada.
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) Parâmetros: AJAXREQUEST=j_id670AJAX:EVENTS_COUNT=1divMovimentarPoll=divMovimentarPolljavax.faces.ViewState=j_id5divMovimentarPoll:poll=divMovimentarPoll:pollautoScroll=
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) Url Requisição: https://pje.cloud.tjpe.jus.br/2g/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) ---------------------------------------------
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) Usuario logado: null
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) Localizacao Fisica: 
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) Localizacao Modelo: 
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) Papel: 
[0m[31m11:33:15,517 ERROR [br.com.itx.exception.ExceptionHandler] (default task-5) ---------------------------------------------
[0m[31m11:33:15,518 ERROR [org.jboss.seam.exception.Exceptions] (default task-5) handled and logged exception: javax.servlet.ServletException: viewId:/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam - View /Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam não pode ser restaurada.
	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:270)
	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:53)
	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at org.wildfly.extension.undertow.deployment.GlobalRequestControllerHandler.handleRequest(GlobalRequestControllerHandler.java:68)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:292)
	at io.undertow.servlet.handlers.ServletInitialHandler.access$100(ServletInitialHandler.java:81)
	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:138)
	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:135)
	at io.undertow.servlet.core.ServletRequestContextThreadSetupAction$1.call(ServletRequestContextThreadSetupAction.java:48)
	at io.undertow.servlet.core.ContextClassLoaderSetupAction$1.call(ContextClassLoaderSetupAction.java:43)
	at org.wildfly.extension.undertow.security.SecurityContextThreadSetupAction.lambda$create$0(SecurityContextThreadSetupAction.java:105)
	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:272)
	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:104)
	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:326)
	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:812)
	at datadog.trace.instrumentation.undertow.UndertowRunnableWrapper.run(UndertowRunnableWrapper.java:27)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
	at java.lang.Thread.run(Thread.java:750)
Caused by: javax.faces.application.ViewExpiredException: viewId:/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam - View /Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam não pode ser restaurada.
	at com.sun.faces.lifecycle.RestoreViewPhase.execute(RestoreViewPhase.java:189)
	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
	at com.sun.faces.lifecycle.RestoreViewPhase.doPhase(RestoreViewPhase.java:102)
	at com.sun.faces.lifecycle.LifecycleImpl.execute(LifecycleImpl.java:118)
	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:265)
	... 83 more

[0m[0m11:33:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:33:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[33m11:33:35,862 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:33:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m11:34:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m11:34:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m11:34:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[33m11:35:06,520 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:35:27,708 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m11:35:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m11:35:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:36:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m11:36:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m11:36:35,486 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[33m11:36:37,524 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:36:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:37:27,798 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m11:37:29,879 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m11:37:59,899 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m11:38:08,536 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:38:27,739 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m11:38:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m11:38:59,889 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m11:39:27,719 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m11:39:29,879 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[33m11:39:39,533 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-4) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:39:59,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m11:40:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m11:40:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m11:40:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[33m11:41:10,523 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:41:27,777 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m11:41:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m11:41:35,486 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m11:41:59,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m11:42:27,708 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m11:42:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[33m11:42:41,539 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:42:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m11:43:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:43:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m11:43:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[33m11:44:12,530 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-13) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:44:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m11:44:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m11:44:59,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m11:45:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m11:45:29,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[33m11:45:43,540 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:45:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m11:46:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m11:46:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m11:46:35,487 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m11:46:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[33m11:47:14,627 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:47:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:47:29,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m11:47:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m11:48:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m11:48:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[33m11:48:45,542 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-16) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:48:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m11:49:27,708 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m11:49:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m11:49:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[33m11:50:16,547 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:50:27,708 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m11:50:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m11:50:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m11:51:27,807 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:51:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m11:51:35,487 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[33m11:51:47,552 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-2) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:51:59,920 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m11:52:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m11:52:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m11:52:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m11:53:18,551 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:53:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m11:53:29,889 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m11:53:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m11:54:27,699 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m11:54:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[33m11:54:49,554 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:54:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m11:55:27,739 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m11:55:29,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m11:55:59,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[33m11:56:20,543 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:56:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m11:56:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m11:56:35,487 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m11:56:59,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m11:57:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m11:57:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[33m11:57:51,546 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:57:59,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m11:58:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m11:58:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m11:58:59,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m11:59:22,550 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m11:59:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m11:59:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m11:59:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m12:00:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:00:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[33m12:00:53,548 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-9) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:00:59,919 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:01:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m12:01:29,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:01:35,488 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:01:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[33m12:02:24,561 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:02:27,738 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m12:02:29,927 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:02:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:03:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:03:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[33m12:03:55,560 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:03:59,928 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m12:04:27,706 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:04:29,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:04:59,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[33m12:05:26,557 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-3) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:05:27,706 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:05:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:05:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:06:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m12:06:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:06:35,488 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[33m12:06:57,562 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:06:59,899 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:07:27,767 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:07:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:07:59,858 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:08:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[33m12:08:28,556 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:08:29,847 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:08:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:09:27,777 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:09:29,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[33m12:09:59,561 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:09:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:10:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:10:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m12:10:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:11:27,709 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:11:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[33m12:11:30,564 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-16) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:11:35,488 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:11:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:12:27,719 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:12:29,848 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:12:59,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m12:13:01,562 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-13) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:13:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:13:29,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:13:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:14:27,730 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:14:29,937 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[33m12:14:32,575 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:14:59,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:15:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:15:29,868 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:15:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[33m12:16:03,573 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-10) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:16:27,739 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:16:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:16:35,489 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:16:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:17:27,767 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:17:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[33m12:17:34,578 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-12) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:17:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:18:27,748 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:18:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:18:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[33m12:19:05,579 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-11) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:19:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:19:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:19:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:20:27,708 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:20:29,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[33m12:20:36,566 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-13) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:20:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:21:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m12:21:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m12:21:35,489 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:21:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[33m12:22:07,571 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:22:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:22:29,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:22:59,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:23:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:23:29,927 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[33m12:23:38,577 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:23:59,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:24:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:24:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:24:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[33m12:25:09,579 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-3) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:25:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:25:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:25:59,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:26:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m12:26:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:26:35,489 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[33m12:26:40,584 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-10) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:26:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:27:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:27:29,858 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m12:27:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[33m12:28:11,576 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:28:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:28:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:28:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:29:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:29:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[33m12:29:42,593 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:29:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:30:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:30:29,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:30:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[33m12:31:13,584 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-13) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:31:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:31:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:31:35,490 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:31:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:32:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:32:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m12:32:44,592 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-2) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:32:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:33:27,746 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:33:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:33:59,847 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[33m12:34:15,591 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:34:27,748 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:34:29,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:34:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m12:35:27,718 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:35:29,846 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[33m12:35:46,600 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-4) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:35:59,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:36:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:36:29,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:36:35,490 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:36:59,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[33m12:37:17,591 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-12) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:37:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m12:37:29,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:37:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:38:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:38:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[33m12:38:48,595 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-16) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:38:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:39:27,726 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:39:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:39:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[33m12:40:19,607 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:40:27,706 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:40:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:40:59,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:41:27,748 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:41:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:41:35,490 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[33m12:41:50,611 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:41:59,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:42:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:42:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m12:42:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[33m12:43:21,594 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-9) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:43:27,718 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:43:29,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m12:43:59,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:44:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:44:29,927 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[33m12:44:52,596 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:44:59,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:45:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:45:29,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:45:59,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[33m12:46:23,608 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:46:27,767 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:46:29,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:46:35,491 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:46:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:47:27,746 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:47:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[33m12:47:54,610 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-12) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:47:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:48:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:48:29,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:48:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m12:49:25,613 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:49:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:49:29,928 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:49:59,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:50:27,720 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:50:29,849 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[33m12:50:56,611 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:50:59,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:51:27,758 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:51:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:51:35,491 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:51:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[33m12:52:27,625 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-10) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:52:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:52:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:52:59,868 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m12:53:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m12:53:29,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[33m12:53:58,615 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:53:59,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m12:54:27,708 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:54:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m12:54:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m12:55:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m12:55:29,618 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-16) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:55:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m12:55:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:56:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m12:56:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m12:56:35,491 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m12:56:59,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[33m12:57:00,623 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-13) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:57:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m12:57:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m12:57:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m12:58:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m12:58:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[33m12:58:31,613 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-9) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m12:58:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m12:59:27,706 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m12:59:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m12:59:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[33m13:00:02,629 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:00:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m13:00:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:00:59,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m13:01:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:01:29,916 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[33m13:01:33,628 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:01:35,492 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:01:59,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:02:27,738 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:02:29,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:02:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[33m13:03:04,619 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-9) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:03:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:03:29,880 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m13:03:59,927 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:04:27,706 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:04:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[33m13:04:35,625 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:04:59,824 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-12) Creating Service {http://ws.pje.cnj.jus.br/}ConsultaPJeService from WSDL: https://pje.cloud.tjpe.jus.br/1g/ConsultaPJe?wsdl
[0m[0m13:04:59,858 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:04:59,986 INFO  [org.hibernate.event.internal.DefaultDeleteEventListener] (default task-12) HHH000114: Handling transient entity in delete processing
[0m[0m13:05:00,037 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-12) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: http://pje-1g-isolado.tjpe-producao-pje.svc.cluster.local:8080/1g/intercomunicacao?wsdl
[0m[0m13:05:00,048 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-12) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: http://pje-1g-isolado.tjpe-producao-pje.svc.cluster.local:8080/1g/intercomunicacao?wsdl
[0m[33m13:05:00,654 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-12) O parametro pje:mni:idsWsdlSistemaExterno no est configurado
[0m[0m13:05:03,641 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-12) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: http://pje-1g-isolado.tjpe-producao-pje.svc.cluster.local:8080/1g/intercomunicacao?wsdl
[0m[0m13:05:03,652 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-12) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: http://pje-1g-isolado.tjpe-producao-pje.svc.cluster.local:8080/1g/intercomunicacao?wsdl
[0m[0m13:05:05,254 INFO  [org.hibernate.event.internal.DefaultDeleteEventListener] (default task-12) HHH000114: Handling transient entity in delete processing
[0m[31m13:05:05,256 ERROR [stderr] (default task-12) java.lang.Exception: Ocorreu um erro no sistema, contacte o administrador!
[0m[31m13:05:05,256 ERROR [stderr] (default task-12) 	at br.com.infox.cliente.home.AbstractIntercomunicacaoHome.enviarProcesso(AbstractIntercomunicacaoHome.java:167)
[0m[31m13:05:05,256 ERROR [stderr] (default task-12) 	at br.com.infox.cliente.home.IntercomunicacaoRetornoHome.enviarProcesso(IntercomunicacaoRetornoHome.java:87)
[0m[31m13:05:05,256 ERROR [stderr] (default task-12) 	at br.com.infox.cliente.home.IntercomunicacaoRetornoHome.retornar(IntercomunicacaoRetornoHome.java:74)
[0m[31m13:05:05,256 ERROR [stderr] (default task-12) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:05:05,256 ERROR [stderr] (default task-12) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:77)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.transaction.TransactionInterceptor$1.work(TransactionInterceptor.java:97)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.util.Work.workInTransaction(Work.java:61)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.transaction.TransactionInterceptor.aroundInvoke(TransactionInterceptor.java:91)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:05:05,257 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at br.com.infox.cliente.home.IntercomunicacaoRetornoHome_$$_javassist_seam_225.retornar(IntercomunicacaoRetornoHome_$$_javassist_seam_225.java)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.el.util.ReflectionUtil.invokeMethod(ReflectionUtil.java:335)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.el.util.ReflectionUtil.invokeMethod(ReflectionUtil.java:280)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstMethodSuffix.getValue(AstMethodSuffix.java:59)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstValue.getValue(AstValue.java:67)
[0m[31m13:05:05,258 ERROR [stderr] (default task-12) 	at org.jboss.el.ValueExpressionImpl.getValue(ValueExpressionImpl.java:186)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at com.sun.facelets.el.TagValueExpression.getValue(TagValueExpression.java:71)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstIdentifier.getValue(AstIdentifier.java:40)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstMethodSuffix.getParameters(AstMethodSuffix.java:27)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstMethodSuffix.getValue(AstMethodSuffix.java:59)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstMethodSuffix.invoke(AstMethodSuffix.java:65)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.jboss.el.parser.AstValue.invoke(AstValue.java:96)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.jboss.el.MethodExpressionImpl.invoke(MethodExpressionImpl.java:276)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at com.sun.facelets.el.TagMethodExpression.invoke(TagMethodExpression.java:68)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at javax.faces.component.MethodBindingMethodExpressionAdapter.invoke(MethodBindingMethodExpressionAdapter.java:88)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at com.sun.faces.application.ActionListenerImpl.processAction(ActionListenerImpl.java:102)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at javax.faces.component.UICommand.broadcast(UICommand.java:387)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.ajax4jsf.component.AjaxActionComponent.broadcast(AjaxActionComponent.java:55)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.ajax4jsf.component.UIInclude.broadcast(UIInclude.java:170)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.ajax4jsf.component.AjaxViewRoot.processEvents(AjaxViewRoot.java:329)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.ajax4jsf.component.AjaxViewRoot.broadcastEventsForPhase(AjaxViewRoot.java:304)
[0m[31m13:05:05,259 ERROR [stderr] (default task-12) 	at org.ajax4jsf.component.AjaxViewRoot.processPhase(AjaxViewRoot.java:261)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.ajax4jsf.component.AjaxViewRoot.processApplication(AjaxViewRoot.java:474)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at com.sun.faces.lifecycle.InvokeApplicationPhase.execute(InvokeApplicationPhase.java:82)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at com.sun.faces.lifecycle.LifecycleImpl.execute(LifecycleImpl.java:118)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:265)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,260 ERROR [stderr] (default task-12) 	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:05:05,261 ERROR [stderr] (default task-12) 	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:53)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
[0m[31m13:05:05,262 ERROR [stderr] (default task-12) 	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.deployment.GlobalRequestControllerHandler.handleRequest(GlobalRequestControllerHandler.java:68)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:292)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler.access$100(ServletInitialHandler.java:81)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:138)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:135)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.core.ServletRequestContextThreadSetupAction$1.call(ServletRequestContextThreadSetupAction.java:48)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.core.ContextClassLoaderSetupAction$1.call(ContextClassLoaderSetupAction.java:43)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.security.SecurityContextThreadSetupAction.lambda$create$0(SecurityContextThreadSetupAction.java:105)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:272)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
[0m[31m13:05:05,263 ERROR [stderr] (default task-12) 	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:104)
[0m[31m13:05:05,264 ERROR [stderr] (default task-12) 	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:326)
[0m[31m13:05:05,264 ERROR [stderr] (default task-12) 	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:812)
[0m[31m13:05:05,264 ERROR [stderr] (default task-12) 	at datadog.trace.instrumentation.undertow.UndertowRunnableWrapper.run(UndertowRunnableWrapper.java:27)
[0m[31m13:05:05,264 ERROR [stderr] (default task-12) 	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
[0m[31m13:05:05,264 ERROR [stderr] (default task-12) 	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
[0m[31m13:05:05,264 ERROR [stderr] (default task-12) 	at java.lang.Thread.run(Thread.java:750)
[0m[33m13:05:05,283 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-12) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:05:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m13:05:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:05:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[33m13:06:06,631 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-2) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:06:27,729 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:06:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:06:35,492 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:06:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:07:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:07:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[33m13:07:37,624 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-12) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:07:59,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:08:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:08:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[33m13:08:49,083 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-5) Invalid cookie header: "Set-Cookie: AWSALB=r9jER5jx/8lEoe6UrYNeGqdcPLB40ugxm+XZY6F8qMhvZ6QBNE9piaYne+Y5QJlLOjoJQL1hFraDSp0c+KaTqtpLrtmsL3orGkCBNrEoB+rOWyLKdJQHBofssFln; Expires=Tue, 29 Sep 2026 16:08:49 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:08:49 GMT
[0m[33m13:08:49,084 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-5) Invalid cookie header: "Set-Cookie: AWSALBCORS=r9jER5jx/8lEoe6UrYNeGqdcPLB40ugxm+XZY6F8qMhvZ6QBNE9piaYne+Y5QJlLOjoJQL1hFraDSp0c+KaTqtpLrtmsL3orGkCBNrEoB+rOWyLKdJQHBofssFln; Expires=Tue, 29 Sep 2026 16:08:49 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:08:49 GMT
[0m[33m13:08:49,092 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-5) Invalid cookie header: "Set-Cookie: AWSALB=sU+pozsuNZq7HPvnX49HOA43hl/kOx3VHfUS0G55p77l89CcXE8f5FARWpMlB5EOgmb+8nLlsv3KFe6MYWsbgwLeO/JcISNnaYPpaGMEJa9fn2p263dMZ8ZlYnvP; Expires=Tue, 29 Sep 2026 16:08:49 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:08:49 GMT
[0m[33m13:08:49,092 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-5) Invalid cookie header: "Set-Cookie: AWSALBCORS=sU+pozsuNZq7HPvnX49HOA43hl/kOx3VHfUS0G55p77l89CcXE8f5FARWpMlB5EOgmb+8nLlsv3KFe6MYWsbgwLeO/JcISNnaYPpaGMEJa9fn2p263dMZ8ZlYnvP; Expires=Tue, 29 Sep 2026 16:08:49 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:08:49 GMT
[0m[33m13:08:49,509 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-1) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:08:49,509 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-1) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:08:49,653 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:08:49,655 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,655 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,655 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,773 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:08:49,774 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,774 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,774 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,884 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:08:49,887 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:08:49,888 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,888 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:49,889 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:50,006 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:08:50,007 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:50,007 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:50,007 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:50,098 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:08:50,099 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:50,099 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:08:50,099 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-1) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[0m13:08:55,529 INFO  [org.keycloak.adapters.KeycloakDeployment] (default task-8) Loaded URLs from https://sso.cloud.pje.jus.br/auth/realms/pje/.well-known/openid-configuration
[0m[0m13:08:59,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[33m13:09:23,472 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-12) Invalid cookie header: "Set-Cookie: AWSALB=XkL5jEUkg58a3ZDDiaiCvXAgEvxFkR6o3BR6AMQJUFsBxcBngfrHfzpy/Y9jVI3ficK7CmyT+eNE+5E/WxlxfmdeHmF+phFYu0p2ZTvBCgCLjxdimzu5pOhqHGtb; Expires=Tue, 29 Sep 2026 16:09:23 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:23 GMT
[0m[33m13:09:23,472 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-12) Invalid cookie header: "Set-Cookie: AWSALBCORS=XkL5jEUkg58a3ZDDiaiCvXAgEvxFkR6o3BR6AMQJUFsBxcBngfrHfzpy/Y9jVI3ficK7CmyT+eNE+5E/WxlxfmdeHmF+phFYu0p2ZTvBCgCLjxdimzu5pOhqHGtb; Expires=Tue, 29 Sep 2026 16:09:23 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:23 GMT
[0m[33m13:09:23,479 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-12) Invalid cookie header: "Set-Cookie: AWSALB=tYqir41twbenmppEE7LakbLbpt+FNhEMrh5Zov9aHd0lCrLAuCbuNk/2LqKfuMrRKaULa9qMSDjC/5VKlb7EIE6TOthzQBWlIFvQ9kGLykAG2QE6eVUevKm9oNnO; Expires=Tue, 29 Sep 2026 16:09:23 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:23 GMT
[0m[33m13:09:23,479 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-12) Invalid cookie header: "Set-Cookie: AWSALBCORS=tYqir41twbenmppEE7LakbLbpt+FNhEMrh5Zov9aHd0lCrLAuCbuNk/2LqKfuMrRKaULa9qMSDjC/5VKlb7EIE6TOthzQBWlIFvQ9kGLykAG2QE6eVUevKm9oNnO; Expires=Tue, 29 Sep 2026 16:09:23 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:23 GMT
[0m[33m13:09:23,916 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-15) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:09:23,916 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-15) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:09:24,088 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:24,089 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,090 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,090 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,207 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:24,208 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,208 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,209 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,311 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:24,315 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:24,316 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,316 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,316 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,327 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:24,328 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,329 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,329 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,341 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:24,342 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,342 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:24,342 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-15) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[0m13:09:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[33m13:09:28,154 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:28,155 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,155 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,156 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,162 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:28,163 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,163 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,163 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,189 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:28,191 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:28,192 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,192 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,192 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,203 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:28,204 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,204 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,204 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,217 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:28,218 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,218 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:28,218 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-14) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[0m13:09:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[33m13:09:34,205 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-7) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:09:34,205 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-7) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:09:34,268 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:34,269 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,269 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,269 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,276 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:34,277 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,277 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,277 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,301 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:34,304 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:34,305 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,305 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,306 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,318 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:34,319 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,319 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,319 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,333 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:09:34,334 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,334 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:34,335 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-7) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:09:37,596 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-9) Invalid cookie header: "Set-Cookie: AWSALB=hehXlenTDdQnqib4K/oyiy/uqLW/wwsqht6c3hEFossfhZYtL3EzR5iL8sUwa86obEtFm9v+z29vAxYBKh4kMPjrkrYkdb/FNfAKRRHIXaImxdsIDyqtGwG8KXYr; Expires=Tue, 29 Sep 2026 16:09:37 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:37 GMT
[0m[33m13:09:37,596 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-9) Invalid cookie header: "Set-Cookie: AWSALBCORS=hehXlenTDdQnqib4K/oyiy/uqLW/wwsqht6c3hEFossfhZYtL3EzR5iL8sUwa86obEtFm9v+z29vAxYBKh4kMPjrkrYkdb/FNfAKRRHIXaImxdsIDyqtGwG8KXYr; Expires=Tue, 29 Sep 2026 16:09:37 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:37 GMT
[0m[33m13:09:37,603 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-9) Invalid cookie header: "Set-Cookie: AWSALB=/1wJ6SOQ76VT/NUcn3plgIhf0MFv41gPjOl8NhUYNfPgaGZ27InqG+DXKt/na+ioKGYX8GVUkEEC6uIMlsYjIXETPAOEqj08gzCIfOLsa0+AFuMtBMEYLcFTyTM9; Expires=Tue, 29 Sep 2026 16:09:37 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:37 GMT
[0m[33m13:09:37,603 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-9) Invalid cookie header: "Set-Cookie: AWSALBCORS=/1wJ6SOQ76VT/NUcn3plgIhf0MFv41gPjOl8NhUYNfPgaGZ27InqG+DXKt/na+ioKGYX8GVUkEEC6uIMlsYjIXETPAOEqj08gzCIfOLsa0+AFuMtBMEYLcFTyTM9; Expires=Tue, 29 Sep 2026 16:09:37 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:09:37 GMT
[0m[33m13:09:38,874 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-6) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:09:38,876 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-3) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:09:38,999 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-1) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:09:38,999 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-7) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[31m13:09:39,004 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-7) Não há parâmetro ativo com nome [pje:analytics:server:url].
[0m[33m13:09:39,008 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-2) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:09:39,010 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-12) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:09:39,012 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-15) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[0m13:09:39,022 INFO  [br.jus.cnj.pje.business.dao.FluxoDAO] (default task-2) LISTA DE TAREFAS - CARREGANDO A PARTIR DO BANCO...
[0m[0m13:09:39,029 INFO  [br.jus.cnj.pje.business.dao.FluxoDAO] (default task-2) LISTA DE TAREFAS - CARREGADO DO BANCO, GERANDO CACHE: {"idPapel":1,"idLocalizacaoModelo":7,"idUsuario":1033048,"query":"SELECT nm_tarefa, count(id_processo_tarefa), MIN(id_task) AS id_task FROM (  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = false  AND ptar.in_bloqueado = false AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado AND EXISTS (SELECT 1 FROM tb_processo_tag pt INNER JOIN tb_tag t on pt.id_tag = t.id INNER JOIN tb_tag_favorita tf on tf.id_tag = pt.id_tag WHERE tf.id_usuario = :idUsuarioFavorito and pt.id_processo = ptar.id_processo_trf AND t.id_localizacao = :idLocalizacaoFisica )  UNION  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = true AND ptar.cd_nivel_acesso <= :nivelAcessoSigilo  AND ptar.in_bloqueado = false AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado AND EXISTS (SELECT 1 FROM tb_processo_tag pt INNER JOIN tb_tag t on pt.id_tag = t.id INNER JOIN tb_tag_favorita tf on tf.id_tag = pt.id_tag WHERE tf.id_usuario = :idUsuarioFavorito and pt.id_processo = ptar.id_processo_trf AND t.id_localizacao = :idLocalizacaoFisica )  UNION  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar  INNER JOIN tb_proc_visibilida_segredo vis on vis.id_processo_trf = ptar.id_processo_trf \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = true AND vis.id_pessoa = :idUsuario AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado AND EXISTS (SELECT 1 FROM tb_processo_tag pt INNER JOIN tb_tag t on pt.id_tag = t.id INNER JOIN tb_tag_favorita tf on tf.id_tag = pt.id_tag WHERE tf.id_usuario = :idUsuarioFavorito and pt.id_processo = ptar.id_processo_trf AND t.id_localizacao = :idLocalizacaoFisica )  ) uniaoPesquisas GROUP BY nm_tarefa","idLocalizacaoFisica":75437,"idUsuarioFavorito":1033048,"idOrgaoJulgadorColegiado":63,"nivelAcessoSigilo":5}
[0m[0m13:09:39,057 INFO  [br.jus.cnj.pje.business.dao.FluxoDAO] (default task-12) LISTA DE TAREFAS - CARREGANDO A PARTIR DO BANCO...
[0m[33m13:09:39,114 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-10) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:09:39,115 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-14) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[31m13:09:39,121 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-14) Não há parâmetro ativo com nome [pje:analytics:token].
[0m[0m13:09:39,121 INFO  [br.jus.cnj.pje.business.dao.FluxoDAO] (default task-12) LISTA DE TAREFAS - CARREGADO DO BANCO, GERANDO CACHE: {"idPapel":1,"idOrgaoJulgadorColegiado":63,"nivelAcessoSigilo":5,"idLocalizacaoModelo":7,"idUsuario":1033048,"query":"SELECT nm_tarefa, count(id_processo_tarefa), MIN(id_task) AS id_task FROM (  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = false  AND ptar.in_bloqueado = false AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado  UNION  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = true AND ptar.cd_nivel_acesso <= :nivelAcessoSigilo  AND ptar.in_bloqueado = false AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado  UNION  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar  INNER JOIN tb_proc_visibilida_segredo vis on vis.id_processo_trf = ptar.id_processo_trf \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = true AND vis.id_pessoa = :idUsuario AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado  ) uniaoPesquisas GROUP BY nm_tarefa"}
[0m[31m13:09:39,122 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-10) Não há parâmetro ativo com nome [pje:analytics:superset:url].
[0m[33m13:09:39,233 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-16) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[31m13:09:39,241 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-16) Não há parâmetro ativo com nome [pje:analytics:jasperserver:url].
[0m[0m13:09:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:10:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:10:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:10:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:11:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:11:29,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:11:35,492 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[33m13:11:35,600 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-11) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[0m13:11:35,620 INFO  [br.jus.cnj.pje.business.dao.FluxoDAO] (default task-11) LISTA DE TAREFAS - CARREGANDO A PARTIR DO BANCO...
[0m[0m13:11:35,630 INFO  [br.jus.cnj.pje.business.dao.FluxoDAO] (default task-11) LISTA DE TAREFAS - CARREGADO DO BANCO, GERANDO CACHE: {"numeroProcesso":"0000769-73.2015.8.17.8201","idPapel":1,"idLocalizacaoModelo":7,"idUsuario":1033048,"query":"SELECT nm_tarefa, count(id_processo_tarefa), MIN(id_task) AS id_task FROM (  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tINNER JOIN tb_processo_trf proctrf ON proctrf.id_processo_trf = ptar.id_processo_trf \t\tINNER JOIN core.tb_processo p ON proctrf.id_processo_trf= p.id_processo \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = false  AND ptar.in_bloqueado = false  AND p.nr_processo = :numeroProcesso AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado  UNION  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tINNER JOIN tb_processo_trf proctrf ON proctrf.id_processo_trf = ptar.id_processo_trf \t\tINNER JOIN core.tb_processo p ON proctrf.id_processo_trf= p.id_processo \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = true AND ptar.cd_nivel_acesso <= :nivelAcessoSigilo  AND ptar.in_bloqueado = false  AND p.nr_processo = :numeroProcesso AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado  UNION  SELECT  ptar.nm_tarefa, ptar.id_processo_tarefa, ptar.id_task \t\tFROM tb_processo_tarefa ptar \t\tINNER JOIN tb_processo_trf proctrf ON proctrf.id_processo_trf = ptar.id_processo_trf \t\tINNER JOIN core.tb_processo p ON proctrf.id_processo_trf= p.id_processo  INNER JOIN tb_proc_visibilida_segredo vis on vis.id_processo_trf = ptar.id_processo_trf \t\tWHERE EXISTS (SELECT 1 FROM tb_proc_localizacao_ibpm tl  WHERE 1=1   \t\t            AND tl.id_task_jbpm = ptar.id_task   \t\t     \t\t AND tl.id_localizacao = :idLocalizacaoModelo    \t\t     \t     AND tl.id_papel = :idPapel)   AND ptar.in_segredo_justica = true AND vis.id_pessoa = :idUsuario  AND p.nr_processo = :numeroProcesso AND ptar.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado  ) uniaoPesquisas GROUP BY nm_tarefa","idOrgaoJulgadorColegiado":63,"nivelAcessoSigilo":5}
[0m[33m13:11:37,168 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-1) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,168 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-7) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,178 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-2) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,182 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-14) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,182 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-16) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,183 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-15) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,183 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-12) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,188 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-10) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,188 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-5) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,188 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-8) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[31m13:11:37,193 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-8) Não há parâmetro ativo com nome [pje:label:filtro:liminar].
[0m[33m13:11:37,216 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-13) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,458 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,458 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-11) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:37,458 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-9) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[31m13:11:37,464 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-11) Não há parâmetro ativo com nome [pje:title:icone:liminar].
[0m[31m13:11:37,465 ERROR [br.jus.cnj.pje.business.dao.ParametroDAO] (default task-9) Não há parâmetro ativo com nome [pje:card:cores_dias_corridos].
[0m[33m13:11:37,486 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro id_ministerio_publico no est configurado
[0m[33m13:11:37,497 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro id_ministerio_publico no est configurado
[0m[33m13:11:37,504 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro id_ministerio_publico no est configurado
[0m[33m13:11:37,505 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro id_ministerio_publico no est configurado
[0m[33m13:11:37,507 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro id_ministerio_publico no est configurado
[0m[33m13:11:37,515 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-4) O parametro id_ministerio_publico no est configurado
[0m[33m13:11:38,033 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-3) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:38,033 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-2) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:38,037 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-14) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:38,068 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[33m13:11:38,072 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[33m13:11:38,072 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[33m13:11:38,072 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[33m13:11:38,072 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[33m13:11:38,072 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[33m13:11:38,417 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.TipoProcessoDocumentoTrf - this operation breaks ==
[0m[31m13:11:38,527 ERROR [stderr] (default task-6) java.security.cert.CertificateParsingException: java.io.IOException: subject key, raw key data not recognised
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.security.x509.X509CertInfo.<init>(X509CertInfo.java:169)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.security.x509.X509CertImpl.parse(X509CertImpl.java:1849)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.security.x509.X509CertImpl.<init>(X509CertImpl.java:189)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.security.provider.X509Factory.parseX509orPKCS7Cert(X509Factory.java:471)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.security.provider.X509Factory.engineGenerateCertificates(X509Factory.java:356)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at java.security.cert.CertificateFactory.generateCertificates(CertificateFactory.java:462)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.service.CertificadoDigitalService.init(CertificadoDigitalService.java:119)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:11:38,528 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,529 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:77)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.service.CertificadoDigitalService_$$_javassist_seam_332.init(CertificadoDigitalService_$$_javassist_seam_332.java)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:11:38,530 ERROR [stderr] (default task-6) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invokeAndWrap(Reflections.java:144)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.callComponentMethod(Component.java:2275)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.callCreateMethod(Component.java:2198)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.newInstance(Component.java:2158)
[0m[31m13:11:38,531 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstance(Component.java:2024)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstance(Component.java:1986)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstance(Component.java:1980)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstanceInAllNamespaces(Component.java:2375)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getValueToInject(Component.java:2327)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.injectAttributes(Component.java:1739)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.inject(Component.java:1557)
[0m[31m13:11:38,532 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:61)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.TransactionInterceptor$1.work(TransactionInterceptor.java:97)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Work.workInTransaction(Work.java:61)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.TransactionInterceptor.aroundInvoke(TransactionInterceptor.java:91)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m13:11:38,533 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.manager.ProcessoDocumentoBinManager_$$_javassist_seam_284.temAssinatura(ProcessoDocumentoBinManager_$$_javassist_seam_284.java)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.manager.DocumentoJudicialService.temAssinatura(DocumentoJudicialService.java:1044)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:11:38,534 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:11:38,535 ERROR [stderr] (default task-6) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:11:38,535 ERROR [stderr] (default task-6) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:11:38,535 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:11:38,535 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
[0m[31m13:11:38,535 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
[0m[31m13:11:38,535 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:77)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.ConversationInterceptor.aroundInvoke(ConversationInterceptor.java:65)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,536 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at org.jboss.seam.security.SecurityInterceptor.aroundInvoke(SecurityInterceptor.java:163)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.manager.DocumentoJudicialService_$$_javassist_seam_141.temAssinatura(DocumentoJudicialService_$$_javassist_seam_141.java)
[0m[31m13:11:38,537 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.manager.SessaoPautaProcessoTrfManager.atualizarEstadoAssinaturasDocumentos(SessaoPautaProcessoTrfManager.java:812)
[0m[31m13:11:38,538 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.manager.SessaoPautaProcessoTrfManager.recuperarAcordaoCompilacao(SessaoPautaProcessoTrfManager.java:799)
[0m[31m13:11:38,538 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:11:38,538 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:11:38,538 ERROR [stderr] (default task-6) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:11:38,538 ERROR [stderr] (default task-6) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.TransactionInterceptor$1.work(TransactionInterceptor.java:97)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Work.workInTransaction(Work.java:61)
[0m[31m13:11:38,539 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.TransactionInterceptor.aroundInvoke(TransactionInterceptor.java:91)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.manager.SessaoPautaProcessoTrfManager_$$_javassist_seam_216.recuperarAcordaoCompilacao(SessaoPautaProcessoTrfManager_$$_javassist_seam_216.java)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.view.fluxo.ElaborarAcordaoAction.inicializarDocumentos(ElaborarAcordaoAction.java:1092)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.view.fluxo.ElaborarAcordaoAction.init(ElaborarAcordaoAction.java:181)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:11:38,540 ERROR [stderr] (default task-6) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:77)
[0m[31m13:11:38,541 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,542 ERROR [stderr] (default task-6) 	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
[0m[31m13:11:38,542 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,542 ERROR [stderr] (default task-6) 	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
[0m[31m13:11:38,542 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
[0m[31m13:11:38,542 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
[0m[31m13:11:38,543 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
[0m[31m13:11:38,543 ERROR [stderr] (default task-6) 	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
[0m[31m13:11:38,543 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.view.fluxo.ElaborarAcordaoAction_$$_javassist_seam_315.init(ElaborarAcordaoAction_$$_javassist_seam_315.java)
[0m[31m13:11:38,543 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
[0m[31m13:11:38,543 ERROR [stderr] (default task-6) 	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
[0m[31m13:11:38,543 ERROR [stderr] (default task-6) 	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
[0m[31m13:11:38,544 ERROR [stderr] (default task-6) 	at java.lang.reflect.Method.invoke(Method.java:498)
[0m[31m13:11:38,544 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
[0m[31m13:11:38,544 ERROR [stderr] (default task-6) 	at org.jboss.seam.util.Reflections.invokeAndWrap(Reflections.java:144)
[0m[31m13:11:38,544 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.callComponentMethod(Component.java:2275)
[0m[31m13:11:38,544 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.callCreateMethod(Component.java:2198)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.newInstance(Component.java:2158)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstance(Component.java:2024)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstance(Component.java:1986)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.Component.getInstance(Component.java:1980)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.Namespace.getComponentInstance(Namespace.java:55)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.Namespace.getComponentInstance(Namespace.java:50)
[0m[31m13:11:38,545 ERROR [stderr] (default task-6) 	at org.jboss.seam.el.SeamELResolver.resolveBase(SeamELResolver.java:148)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at org.jboss.seam.el.SeamELResolver.getValue(SeamELResolver.java:51)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at com.sun.faces.el.DemuxCompositeELResolver._getValue(DemuxCompositeELResolver.java:173)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at com.sun.faces.el.DemuxCompositeELResolver.getValue(DemuxCompositeELResolver.java:200)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at org.jboss.el.parser.AstIdentifier.getValue(AstIdentifier.java:44)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at org.jboss.el.ValueExpressionImpl.getValue(ValueExpressionImpl.java:186)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at com.sun.facelets.el.TagValueExpression.getValue(TagValueExpression.java:71)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at org.jboss.el.parser.AstIdentifier.getValue(AstIdentifier.java:40)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at org.jboss.el.parser.AstValue.getValue(AstValue.java:63)
[0m[31m13:11:38,546 ERROR [stderr] (default task-6) 	at org.jboss.el.ValueExpressionImpl.getValue(ValueExpressionImpl.java:186)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.el.TagValueExpression.getValue(TagValueExpression.java:71)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jstl.core.ForEachHandler.apply(ForEachHandler.java:121)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,547 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.DefineHandler.applyDefinition(DefineHandler.java:64)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:136)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext$TemplateManager.apply(DefaultFaceletContext.java:337)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeDefinition(DefaultFaceletContext.java:307)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.InsertHandler.apply(InsertHandler.java:68)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,548 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:124)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:248)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:294)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:273)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeFacelet(DefaultFaceletContext.java:140)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:116)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:248)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:294)
[0m[31m13:11:38,549 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:273)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeFacelet(DefaultFaceletContext.java:140)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.IncludeHandler.apply(IncludeHandler.java:66)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:124)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,550 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:248)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:294)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:273)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeFacelet(DefaultFaceletContext.java:140)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at org.ajax4jsf.taglib.html.facelets.IncludeHandler.applyNextHandler(IncludeHandler.java:81)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at br.com.itx.jsf.RepeatHandler.apply(RepeatHandler.java:59)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jstl.core.IfHandler.apply(IfHandler.java:54)
[0m[31m13:11:38,551 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:124)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:248)
[0m[31m13:11:38,552 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:294)
[0m[31m13:11:38,553 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:273)
[0m[31m13:11:38,553 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeFacelet(DefaultFaceletContext.java:140)
[0m[31m13:11:38,553 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.IncludeHandler.apply(IncludeHandler.java:66)
[0m[31m13:11:38,553 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,553 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,553 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jstl.core.IfHandler.apply(IfHandler.java:54)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jstl.core.IfHandler.apply(IfHandler.java:54)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:124)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:248)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:294)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeFacelet(DefaultFaceletContext.java:268)
[0m[31m13:11:38,554 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.UserTagHandler.apply(UserTagHandler.java:98)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jstl.core.IfHandler.apply(IfHandler.java:54)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.DefineHandler.applyDefinition(DefineHandler.java:64)
[0m[31m13:11:38,555 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:136)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext$TemplateManager.apply(DefaultFaceletContext.java:337)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeDefinition(DefaultFaceletContext.java:307)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.InsertHandler.apply(InsertHandler.java:68)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,556 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.applyNextHandler(ComponentHandler.java:360)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.jsf.ComponentHandler.apply(ComponentHandler.java:190)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.CompositeFaceletHandler.apply(CompositeFaceletHandler.java:47)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:248)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:294)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.include(DefaultFacelet.java:273)
[0m[31m13:11:38,557 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFaceletContext.includeFacelet(DefaultFaceletContext.java:140)
[0m[31m13:11:38,558 ERROR [stderr] (default task-6) 	at com.sun.facelets.tag.ui.CompositionHandler.apply(CompositionHandler.java:116)
[0m[31m13:11:38,558 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.NamespaceHandler.apply(NamespaceHandler.java:49)
[0m[31m13:11:38,558 ERROR [stderr] (default task-6) 	at com.sun.facelets.compiler.EncodingHandler.apply(EncodingHandler.java:39)
[0m[31m13:11:38,558 ERROR [stderr] (default task-6) 	at com.sun.facelets.impl.DefaultFacelet.apply(DefaultFacelet.java:95)
[0m[31m13:11:38,558 ERROR [stderr] (default task-6) 	at com.sun.facelets.FaceletViewHandler.buildView(FaceletViewHandler.java:526)
[0m[31m13:11:38,558 ERROR [stderr] (default task-6) 	at com.sun.facelets.FaceletViewHandler.renderView(FaceletViewHandler.java:569)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at org.ajax4jsf.application.ViewHandlerWrapper.renderView(ViewHandlerWrapper.java:100)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at org.ajax4jsf.application.AjaxViewHandler.renderView(AjaxViewHandler.java:176)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at com.sun.faces.lifecycle.RenderResponsePhase.execute(RenderResponsePhase.java:110)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at com.sun.faces.lifecycle.LifecycleImpl.render(LifecycleImpl.java:139)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:266)
[0m[31m13:11:38,559 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
[0m[31m13:11:38,560 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,561 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:11:38,562 ERROR [stderr] (default task-6) 	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
[0m[31m13:11:38,563 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:11:38,563 ERROR [stderr] (default task-6) 	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
[0m[31m13:11:38,563 ERROR [stderr] (default task-6) 	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
[0m[31m13:11:38,563 ERROR [stderr] (default task-6) 	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
[0m[31m13:11:38,563 ERROR [stderr] (default task-6) 	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
[0m[31m13:11:38,563 ERROR [stderr] (default task-6) 	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
[0m[31m13:11:38,564 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:53)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
[0m[31m13:11:38,565 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.deployment.GlobalRequestControllerHandler.handleRequest(GlobalRequestControllerHandler.java:68)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:292)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler.access$100(ServletInitialHandler.java:81)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:138)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler$2.call(ServletInitialHandler.java:135)
[0m[31m13:11:38,566 ERROR [stderr] (default task-6) 	at io.undertow.servlet.core.ServletRequestContextThreadSetupAction$1.call(ServletRequestContextThreadSetupAction.java:48)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at io.undertow.servlet.core.ContextClassLoaderSetupAction$1.call(ContextClassLoaderSetupAction.java:43)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.security.SecurityContextThreadSetupAction.lambda$create$0(SecurityContextThreadSetupAction.java:105)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at org.wildfly.extension.undertow.deployment.UndertowDeploymentInfoService$UndertowThreadSetupAction.lambda$create$0(UndertowDeploymentInfoService.java:1508)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:272)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:104)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:326)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:812)
[0m[31m13:11:38,567 ERROR [stderr] (default task-6) 	at datadog.trace.instrumentation.undertow.UndertowRunnableWrapper.run(UndertowRunnableWrapper.java:27)
[0m[31m13:11:38,568 ERROR [stderr] (default task-6) 	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
[0m[31m13:11:38,568 ERROR [stderr] (default task-6) 	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
[0m[31m13:11:38,568 ERROR [stderr] (default task-6) 	at java.lang.Thread.run(Thread.java:750)
[0m[31m13:11:38,569 ERROR [stderr] (default task-6) Caused by: java.io.IOException: subject key, raw key data not recognised
[0m[31m13:11:38,569 ERROR [stderr] (default task-6) 	at sun.security.x509.X509Key.parse(X509Key.java:174)
[0m[31m13:11:38,569 ERROR [stderr] (default task-6) 	at sun.security.x509.CertificateX509Key.<init>(CertificateX509Key.java:75)
[0m[31m13:11:38,569 ERROR [stderr] (default task-6) 	at sun.security.x509.X509CertInfo.parse(X509CertInfo.java:667)
[0m[31m13:11:38,569 ERROR [stderr] (default task-6) 	at sun.security.x509.X509CertInfo.<init>(X509CertInfo.java:167)
[0m[31m13:11:38,569 ERROR [stderr] (default task-6) 	... 335 more
[0m[31m13:11:38,570 ERROR [stderr] (default task-6) Caused by: java.security.InvalidKeyException: raw key data not recognised
[0m[31m13:11:38,570 ERROR [stderr] (default task-6) 	at sun.security.x509.X509Key.buildX509Key(X509Key.java:227)
[0m[31m13:11:38,570 ERROR [stderr] (default task-6) 	at sun.security.x509.X509Key.parse(X509Key.java:170)
[0m[31m13:11:38,570 ERROR [stderr] (default task-6) 	... 338 more
[0m[31m13:11:38,571 ERROR [stderr] (default task-6) Caused by: java.security.spec.InvalidKeySpecException: raw key data not recognised
[0m[31m13:11:38,571 ERROR [stderr] (default task-6) 	at org.bouncycastle.jcajce.provider.asymmetric.edec.BCEdDSAPublicKey.<init>(Unknown Source)
[0m[31m13:11:38,571 ERROR [stderr] (default task-6) 	at org.bouncycastle.jcajce.provider.asymmetric.edec.KeyFactorySpi.engineGeneratePublic(Unknown Source)
[0m[31m13:11:38,571 ERROR [stderr] (default task-6) 	at java.security.KeyFactory.generatePublic(KeyFactory.java:334)
[0m[31m13:11:38,571 ERROR [stderr] (default task-6) 	at sun.security.x509.X509Key.buildX509Key(X509Key.java:223)
[0m[31m13:11:38,572 ERROR [stderr] (default task-6) 	... 339 more
[0m[33m13:11:38,734 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:11:38,735 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:11:38,735 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:11:38,762 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:11:38,762 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:11:38,765 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:11:38,766 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:11:38,766 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-6) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:11:46,041 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-8) O parametro ENV_PJE_DOCS_URL no est configurado
[0m[33m13:11:46,130 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-8) HHH000179: Narrowing proxy to class org.jbpm.graph.node.TaskNode - this operation breaks ==
[0m[0m13:11:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m13:12:02,480 INFO  [br.com.infox.ibpm.jbpm.TaskInstanceHome] (default task-5) Liberando taskInstance 36.492.734 do usuário.
[0m[0m13:12:27,770 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:12:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[33m13:12:30,211 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-10) Invalid cookie header: "Set-Cookie: AWSALB=Zqfj+nM0fygFjSh7eqGRTyI9kV6cIF7I7ACgHueHIXjR/sXYUseMoD491OpBv27Tfc1gyox7yEEZ6Bd9f6UxA4UxbUGriyXK0Syff+i/ElAscmsN9J8Nn2s049hd; Expires=Tue, 29 Sep 2026 16:12:30 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:12:30 GMT
[0m[33m13:12:30,211 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-10) Invalid cookie header: "Set-Cookie: AWSALBCORS=Zqfj+nM0fygFjSh7eqGRTyI9kV6cIF7I7ACgHueHIXjR/sXYUseMoD491OpBv27Tfc1gyox7yEEZ6Bd9f6UxA4UxbUGriyXK0Syff+i/ElAscmsN9J8Nn2s049hd; Expires=Tue, 29 Sep 2026 16:12:30 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:12:30 GMT
[0m[33m13:12:30,217 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-10) Invalid cookie header: "Set-Cookie: AWSALB=mCZU0hy9K/VF3JJ7hNEKlx24KFBWNqmnPsIQAlHOAo+4cJl9O+HdNuwMuShEHPt1Qxjx0Upblaip8XWeHO0qRXvQRnN1FDr4zC+wJWtgsrErxTua8bomdQf4sbrK; Expires=Tue, 29 Sep 2026 16:12:30 GMT; Path=/". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:12:30 GMT
[0m[33m13:12:30,217 WARN  [org.apache.http.client.protocol.ResponseProcessCookies] (default task-10) Invalid cookie header: "Set-Cookie: AWSALBCORS=mCZU0hy9K/VF3JJ7hNEKlx24KFBWNqmnPsIQAlHOAo+4cJl9O+HdNuwMuShEHPt1Qxjx0Upblaip8XWeHO0qRXvQRnN1FDr4zC+wJWtgsrErxTua8bomdQf4sbrK; Expires=Tue, 29 Sep 2026 16:12:30 GMT; Path=/; SameSite=None; Secure". Invalid 'expires' attribute: Tue, 29 Sep 2026 16:12:30 GMT
[0m[33m13:12:30,684 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-5) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:12:30,684 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-5) O parametro ENV_PSE_ENABLED no est configurado
[0m[33m13:12:30,913 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:12:30,914 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:30,915 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:30,915 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,018 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:12:31,020 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,020 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,020 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,118 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:12:31,143 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:12:31,144 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,144 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,145 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,279 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:12:31,280 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,281 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,281 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,389 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.PessoaFisica - this operation breaks ==
[0m[33m13:12:31,390 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,391 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[33m13:12:31,391 WARN  [org.hibernate.engine.internal.StatefulPersistenceContext] (default task-5) HHH000179: Narrowing proxy to class br.jus.pje.nucleo.entidades.Pessoa - this operation breaks ==
[0m[0m13:12:59,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:13:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m13:13:29,856 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:13:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:14:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:14:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:14:59,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:15:27,766 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m13:15:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:15:59,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:16:27,726 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m13:16:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:16:35,493 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:16:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:17:27,738 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:17:29,856 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:17:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:18:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:18:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:18:59,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:19:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:19:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:19:59,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:20:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:20:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:20:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:21:27,726 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m13:21:29,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:21:35,493 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:21:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:22:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:22:29,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:22:59,916 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:23:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m13:23:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:23:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m13:24:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:24:29,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:24:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:25:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:25:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:25:59,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:26:27,746 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:26:29,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:26:35,493 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:26:59,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:27:27,766 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:27:29,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:27:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:28:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:28:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m13:28:59,836 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:29:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:29:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:29:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:30:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:30:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m13:30:59,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:31:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:31:29,856 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m13:31:35,494 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:31:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:32:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:32:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:32:59,890 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:33:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m13:33:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:33:59,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:34:27,706 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:34:29,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:34:59,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:35:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:35:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:35:59,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:36:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:36:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:36:35,494 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:36:59,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:37:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:37:29,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:37:59,868 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:38:27,768 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:38:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:38:59,927 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:39:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:39:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:39:59,918 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:40:27,748 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m13:40:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:40:59,906 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:41:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:41:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:41:35,495 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:41:59,856 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:42:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:42:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:42:59,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:43:27,740 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:43:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:43:59,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:44:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:44:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m13:44:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:45:27,767 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:45:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:45:59,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:46:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:46:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:46:35,495 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:46:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:47:27,720 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:47:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:47:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:48:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:48:29,910 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:48:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:49:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:49:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:49:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:50:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:50:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m13:50:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:51:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m13:51:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:51:35,495 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:51:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:52:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:52:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m13:52:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m13:53:27,750 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m13:53:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:53:59,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:54:27,697 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:54:29,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m13:54:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:55:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m13:55:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m13:55:59,857 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m13:56:27,736 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-5) Destroying HttpSession after REST request
[0m[0m13:56:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:56:35,496 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m13:56:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m13:57:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m13:57:29,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:57:59,858 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:58:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m13:58:29,866 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m13:58:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m13:59:27,707 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m13:59:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m13:59:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m14:00:27,756 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m14:00:29,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m14:00:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:01:27,757 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-7) Destroying HttpSession after REST request
[0m[0m14:01:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m14:01:35,496 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m14:01:59,856 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:02:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:02:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m14:02:59,908 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m14:03:27,728 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:03:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m14:03:59,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:04:27,717 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m14:04:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m14:04:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:05:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m14:05:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:05:59,927 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m14:06:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:06:29,878 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m14:06:35,496 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m14:06:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:07:27,716 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-13) Destroying HttpSession after REST request
[0m[0m14:07:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m14:07:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:08:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:08:29,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m14:08:59,889 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m14:09:27,747 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m14:09:29,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m14:09:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-6) Destroying HttpSession after REST request
[0m[0m14:10:27,718 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m14:10:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-16) Destroying HttpSession after REST request
[0m[0m14:10:59,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m14:11:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m14:11:29,907 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m14:11:35,497 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m14:11:59,896 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-11) Destroying HttpSession after REST request
[0m[0m14:12:27,756 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-8) Destroying HttpSession after REST request
[0m[0m14:12:29,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m14:12:59,897 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m14:13:27,697 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-15) Destroying HttpSession after REST request
[0m[0m14:13:29,886 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:13:59,898 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m14:14:27,697 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-3) Destroying HttpSession after REST request
[0m[0m14:14:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m14:14:59,888 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:15:27,767 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-12) Destroying HttpSession after REST request
[0m[0m14:15:29,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-10) Destroying HttpSession after REST request
[0m[0m14:15:59,876 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m14:16:27,737 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-4) Destroying HttpSession after REST request
[0m[0m14:16:29,867 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
[0m[0m14:16:35,497 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
[0m[0m14:16:59,877 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-1) Destroying HttpSession after REST request
[0m[0m14:17:27,727 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-2) Destroying HttpSession after REST request
[0m[0m14:17:29,887 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-9) Destroying HttpSession after REST request
[0m[0m14:17:59,917 INFO  [org.jboss.seam.resteasy.ResteasyResourceAdapter] (default task-14) Destroying HttpSession after REST request
